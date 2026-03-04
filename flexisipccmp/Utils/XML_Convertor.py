# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import datetime
import re
from typing import Union
import icalendar
import logging
from fastapi import HTTPException, Request
from lxml import etree as LET
from flexisipccmp.CCMPRequestManager.ccmpRequest import (
    CCMPOperation,
    CCMPRequest,
    CCMPRequestType,
    CCMPResponse,
    CCMPRequestTypeAttribute,
    CCMPResponseTypeAttribute,
)
from flexisipccmp.Utils.FieldsUtils import fieldsUtils
from flexisipccmp.Conference.Conference import (
    ConferenceInfo,
    ConferenceInfoSummary,
    ConferenceListSearchFilters,
    UserInfo,
    ParticipantRole,
)
from flexisipccmp.Utils.XML_Checker import XMLChecker
from flexisipccmp.customExceptions import HTTPCCMPException

logger = logging.getLogger(__name__)

CCMP_NAMESPACE = "urn:ietf:params:xml:ns:xcon-ccmp"
INFO_NAMESPACE = "urn:ietf:params:xml:ns:conference-info"
XCON_NAMESPACE = "urn:ietf:params:xml:ns:xcon-conference-info"
XSI_NAMESPACE = "http://www.w3.org/2001/XMLSchema-instance"


# -------------------------------------
# ---    XML <-> UserInfo    ---
# -------------------------------------


def participantInfoToXML(participantInfo: UserInfo) -> LET._Element:
    """
    Convert and return a XML following the CCMP representation from a participantInfo element

    Parameters:
    - participantInfo: The UserInfo object to convert
    - config: The configuration of the application

    Return: The XML in a etree.Element object
    """
    logger.debug("Convert a Participant Info object to an XML Element")
    userElement = LET.Element(
        f"{{{INFO_NAMESPACE}}}user",
        attrib={"entity": participantInfo.id},
    )
    userAssociatedAors = LET.SubElement(
        userElement, f"{{{INFO_NAMESPACE}}}associated-aors"
    )
    userAssociatedAorsEntry = LET.SubElement(
        userAssociatedAors, f"{{{INFO_NAMESPACE}}}entry"
    )
    userAssociatedAorsEntryURI = LET.SubElement(
        userAssociatedAorsEntry, f"{{{INFO_NAMESPACE}}}uri"
    )
    userAssociatedAorsEntryURI.text = participantInfo.sipURI
    userRolesElement = LET.SubElement(userElement, f"{{{INFO_NAMESPACE}}}roles")
    if participantInfo.isParticipant:
        userParticipantRoleEntry = LET.SubElement(
            userRolesElement, f"{{{INFO_NAMESPACE}}}entry"
        )
        userParticipantRoleEntry.text = "participant"
    if participantInfo.isOrganizer:
        userParticipantRoleEntry = LET.SubElement(
            userRolesElement, f"{{{INFO_NAMESPACE}}}entry"
        )
        userParticipantRoleEntry.text = "organizer"

    return userElement


def XMLToUserInfo(xml: LET._Element) -> UserInfo:
    """
    Convert and return a UserInfo using the information in a XML following the CCMP representation
    Raise a HTTPException if the conversion has failed

    Parameters:
    - xml : The XML with the parent element user
    - config: The configuration of the application

    Return: A UserInfo object
    """
    logger.debug("Convert an XML Element to a User Info object")

    userEntity = getXMLNotNullAttribute(xml, "entity")
    userRolesElement = xml.find(f"{{{INFO_NAMESPACE}}}roles")
    userRolesEntry = (
        userRolesElement.findall(f"{{{INFO_NAMESPACE}}}entry")
        if userRolesElement is not None
        else []
    )
    userIsParticipant = False
    userIsOrganizer = False
    userRoles: list[str] = []
    for entry in userRolesEntry:
        if entry.text is None:
            logger.warning(f"user {userEntity} has an empty entry role")
            raise HTTPException(
                detail=f"user {userEntity} has an empty entry role", status_code=400
            )
        userRoles.append(entry.text)
    if "participant" in userRoles:
        userIsParticipant = True
    if "organizer" in userRoles:
        userIsOrganizer = True
    participantInfo = UserInfo(
        id=userEntity,
        sipURI=None,
        role=ParticipantRole.ParticipantRoleUnknown,
        isParticipant=userIsParticipant,
        isOrganizer=userIsOrganizer,
    )
    logger.debug(f"Extract the following User Info : {participantInfo}")
    return participantInfo


# -------------------------------------
# --- XML <-> list[UserInfo] ---
# -------------------------------------


def participantsInfoToXML(participantsInfo: list[UserInfo]) -> LET._Element:
    """
    Convert and return a XML following the CCMP representation from a list of participantInfo element

    Parameters:
    - participantsInfo: The list of UserInfo object to convert
    - config: The configuration of the application

    Return: The XML in a etree.Element object
    """
    logger.debug("Convert a list of Participant Info object to an XML Element")

    usersElement = LET.Element(f"{{{INFO_NAMESPACE}}}users")
    allowedUsersListElement = LET.SubElement(
        usersElement, f"{{{XCON_NAMESPACE}}}allowed-users-list"
    )
    for user in participantsInfo:
        if user.isParticipant:
            # Create the target in allowed-users-list
            LET.SubElement(
                allowedUsersListElement,
                f"{{{XCON_NAMESPACE}}}target",
                {"uri": user.id, "method": "dial-in"},
            )

        # Create the user in users
        usersElement.append(participantInfoToXML(user))

    return usersElement


def XMLToUsersInfo(xml: LET._Element) -> list[UserInfo]:
    """
    Convert and return a list of UserInfo using the information in a XML following the CCMP representation
    Raise a HTTPException if the conversion has failed

    Parameters:
    - xml : The XML with the parent element users
    - config: The configuration of the application

    Return: A list of UserInfo object
    """
    # Find allowed participant list
    confAllowedUsersListElement = findUniqueXMLNotNullElement(
        xml, f"{{{XCON_NAMESPACE}}}allowed-users-list"
    )
    confAllowedUsersListTargetElements = confAllowedUsersListElement.findall(
        f"{{{XCON_NAMESPACE}}}target"
    )
    if len(confAllowedUsersListTargetElements) == 0:
        logger.warning("Could not find at least one allowed-user in the conference")
        raise HTTPException(
            detail="Could not find at least one allowed-user in the conference",
            status_code=400,
        )
    participantsInfoDict: dict[str, UserInfo] = {}
    # Generate the list of participant
    userElements = xml.findall("user")
    for userElement in userElements:
        participantInfo = XMLToUserInfo(userElement)
        participantsInfoDict[participantInfo.id] = participantInfo
    # Update the role and add other users if needed
    for target in confAllowedUsersListTargetElements:
        targetURI = getXMLNotNullAttribute(target, "uri")
        targetID = (
            fieldsUtils.createXCONUserIDFromSIPUserURI(targetURI)
            if targetURI.find("sip:") == 0
            else targetURI
            if targetURI.find("xcon-userid:") == 0
            else None
        )
        if targetID is None:
            logger.warning(f"User URI '{targetURI}' is not sip or xcon-userid")
            raise HTTPException(
                detail=f"User URI '{targetURI}' is not sip or xcon-userid",
                status_code=400,
            )
        actualUserInfo = participantsInfoDict.get(targetID)
        if actualUserInfo:
            actualUserInfo.role = ParticipantRole.ParticipantRoleSpeaker
        else:
            participantsInfoDict[targetID] = UserInfo(
                id=targetID,
                sipURI=None,
                role=ParticipantRole.ParticipantRoleSpeaker,
                isParticipant=True,
                isOrganizer=False,
            )
    participantsInfo: list[UserInfo] = list(participantsInfoDict.values())
    logger.debug(f"Extract the following list of Participant Info : {participantsInfo}")
    return participantsInfo


# -------------------------------------
# ---     XML <-> ConferenceInfo    ---
# -------------------------------------
def conferenceInfoToXML(
    conferenceInfo: ConferenceInfo, operation: CCMPOperation
) -> LET._Element:
    """
    Convert and return a XML following the CCMP representation from a conferenceInfo element

    Parameters:
    - conferenceInfo: The ConferenceInfo object to convert
    - config: The configuration of the application

    Return: The XML in a etree.Element object
    """

    logger.debug("Convert a Conference Info object to an XML Element")

    # --- Create confInfo XML element
    returnElement: LET._Element = LET.Element("confInfo")

    conferenceDescriptionElement = LET.SubElement(
        returnElement, f"{{{INFO_NAMESPACE}}}conference-description"
    )

    # --- Set conference ID
    if conferenceInfo.confId is None:
        logger.warning("Could not create a confInfo xml element without an uri")
        raise HTTPException(
            detail="Could not create a confInfo xml element without an uri",
            status_code=500,
        )
    returnElement.set("entity", conferenceInfo.confId)

    # --- Set subject
    conferenceSubjectElement = LET.SubElement(
        conferenceDescriptionElement, f"{{{INFO_NAMESPACE}}}subject"
    )
    conferenceSubjectElement.text = conferenceInfo.subject

    # --- Set conference URI
    if conferenceInfo.uri is not None:
        confURIsElement = LET.SubElement(
            conferenceDescriptionElement, f"{{{INFO_NAMESPACE}}}conf-uris"
        )
        confURIEntryElement = LET.SubElement(
            confURIsElement, f"{{{INFO_NAMESPACE}}}entry"
        )
        confURIElement = LET.SubElement(confURIEntryElement, f"{{{INFO_NAMESPACE}}}uri")
        confURIElement.text = conferenceInfo.uri

    # --- Set available media
    availableMediaElement = LET.SubElement(
        conferenceDescriptionElement, f"{{{INFO_NAMESPACE}}}available-media"
    )
    # Audio
    audioAvailableMediaElement = LET.SubElement(
        availableMediaElement, f"{{{INFO_NAMESPACE}}}entry"
    )
    audioAvailableMediaElement.set("label", "audio")
    audioAvailableMediaDisplayTextElement = LET.SubElement(
        audioAvailableMediaElement, f"{{{INFO_NAMESPACE}}}display-text"
    )
    audioAvailableMediaDisplayTextElement.text = "audio"
    audioAvailableMediaTypeElement = LET.SubElement(
        audioAvailableMediaElement, f"{{{INFO_NAMESPACE}}}type"
    )
    audioAvailableMediaTypeElement.text = "audio"
    audioAvailableMediaStatusElement = LET.SubElement(
        audioAvailableMediaElement, f"{{{INFO_NAMESPACE}}}status"
    )
    audioAvailableMediaStatusElement.text = "sendrecv"
    # Video
    videoAvailableMediaElement = LET.SubElement(
        availableMediaElement, f"{{{INFO_NAMESPACE}}}entry"
    )
    videoAvailableMediaElement.set("label", "video")
    videoAvailableMediaDisplayTextElement = LET.SubElement(
        videoAvailableMediaElement, f"{{{INFO_NAMESPACE}}}display-text"
    )
    videoAvailableMediaDisplayTextElement.text = "video"
    videoAvailableMediaTypeElement = LET.SubElement(
        videoAvailableMediaElement, f"{{{INFO_NAMESPACE}}}type"
    )
    videoAvailableMediaTypeElement.text = "video"
    videoAvailableMediaStatusElement = LET.SubElement(
        videoAvailableMediaElement, f"{{{INFO_NAMESPACE}}}status"
    )
    videoAvailableMediaStatusElement.text = "sendrecv"
    audioAvailableMediaStatusElement.text = "sendrecv"
    # Chat
    chatAvailableMediaElement = LET.SubElement(
        availableMediaElement, f"{{{INFO_NAMESPACE}}}entry"
    )
    chatAvailableMediaElement.set("label", "chat")
    chatAvailableMediaDisplayTextElement = LET.SubElement(
        chatAvailableMediaElement, f"{{{INFO_NAMESPACE}}}display-text"
    )
    chatAvailableMediaDisplayTextElement.text = "text"
    chatAvailableMediaTypeElement = LET.SubElement(
        chatAvailableMediaElement, f"{{{INFO_NAMESPACE}}}type"
    )
    chatAvailableMediaTypeElement.text = "text"
    chatAvailableMediaStatusElement = LET.SubElement(
        chatAvailableMediaElement, f"{{{INFO_NAMESPACE}}}status"
    )
    chatAvailableMediaStatusElement.text = "inactive"

    # -- Set description
    conferenceFreeTextElement = LET.SubElement(
        conferenceDescriptionElement, f"{{{INFO_NAMESPACE}}}free-text"
    )
    conferenceFreeTextElement.text = conferenceInfo.description

    # --- Set the conference time and duration
    if conferenceInfo.conferenceTime is None:
        logger.warning(
            "Could not create a confInfo xml element without a conferenceTime"
        )
        raise HTTPException(
            detail="Could not create a confInfo xml element without a conferenceTime",
            status_code=500,
        )
    if conferenceInfo.duration is None:
        logger.warning("Could not create a confInfo xml element without a duration")
        raise HTTPException(
            detail="Could not create a confInfo xml element without a duration",
            status_code=500,
        )
    calendar = icalendar.Calendar()
    calendar.add("version", "2.0")
    calendar.add("method", operation.upper())
    calendar.add("prodid", "flexisip-ccmp")
    event = icalendar.Event()
    if conferenceInfo.icsUID:
        event.add("uid", conferenceInfo.icsUID)
    event.add(
        "dtstart",
        datetime.datetime.fromtimestamp(
            conferenceInfo.conferenceTime, datetime.timezone.utc
        ),
    )
    event.add(
        "dtend",
        datetime.datetime.fromtimestamp(
            conferenceInfo.conferenceTime + conferenceInfo.duration * 60,
            datetime.timezone.utc,
        ),
    )
    event.add("dtstamp", datetime.datetime.now())
    calendar.add_component(event)
    conferenceTimeElement = LET.SubElement(
        conferenceDescriptionElement, f"{{{XCON_NAMESPACE}}}conference-time"
    )
    conferenceTimeEntryElement = LET.SubElement(
        conferenceTimeElement, f"{{{XCON_NAMESPACE}}}entry"
    )
    conferenceTimeEntryBaseElement = LET.SubElement(
        conferenceTimeEntryElement, f"{{{XCON_NAMESPACE}}}base"
    )
    conferenceTimeEntryBaseElement.text = calendar.to_ical().decode(encoding="utf-8")

    # --- Set the users
    returnElement.append(participantsInfoToXML(conferenceInfo.users))

    return returnElement


def XMLToConferenceInfo(confInfo: LET._Element) -> ConferenceInfo:
    """
    Convert and return a ConferenceInfo using the information in a XML following the CCMP representation
    Raise a HTTPException if the conversion has failed

    Parameters:
    - confInfo : The XML with the parent element confInfo
    - confUserId: (optional) ID of the conference user
    - confObjId: (optional) ID of the conference object
    - config: The configuration of the application

    Return: A ConferenceInfo object
    """
    logger.debug("Convert an XML Element to a Conference Info object")

    confId: Union[str, None] = None
    subject: Union[str, None] = None
    uri: Union[str, None] = None
    organizer: Union[str, None] = None
    description: Union[str, None] = None
    conferenceTime: Union[int, None] = None
    duration: Union[int, None] = None
    # localAccount: object
    users: list[UserInfo] = []
    icsUID: Union[str, None] = None

    try:
        # --- Get conference ID
        xconObjId = getXMLNotNullAttribute(confInfo, "entity")
        confId = xconObjId

        confDescriptionInformation = confInfo.find(
            f"{{{INFO_NAMESPACE}}}conference-description"
        )

        if confDescriptionInformation is not None:
            # --- Get conference subject
            subjectElement = confDescriptionInformation.find(
                f"{{{INFO_NAMESPACE}}}subject"
            )
            subject = (
                None
                if subjectElement is None
                else subjectElement.text
                if subjectElement.text is not None
                else ""
            )

            # --- Get conference description
            freeTextElement = confDescriptionInformation.find(
                f"{{{INFO_NAMESPACE}}}free-text"
            )
            description = (
                None
                if freeTextElement is None
                else freeTextElement.text
                if freeTextElement.text is not None
                else ""
            )

            # --- Get conference URI
            urisElement = confDescriptionInformation.find(
                f"{{{INFO_NAMESPACE}}}conf-uris"
            )
            logger.info("toto")
            logger.info(urisElement)
            if urisElement is not None:
                uriEntryElements = urisElement.findall(f"{{{INFO_NAMESPACE}}}entry")
                logger.info(uriEntryElements)
                if len(uriEntryElements) > 1:
                    logger.warning(
                        f"conf-uris should have maximum one entry, {len(uriEntryElements)} entry find"
                    )
                    raise HTTPException(
                        detail=f"conf-uris should have maximum one entry, {len(uriEntryElements)} entry find",
                        status_code=400,
                    )
                logger.info(uriEntryElements)
                if len(uriEntryElements) == 1:
                    conferenceURIElement = findUniqueXMLNotNullElement(
                        uriEntryElements[0], f"{{{INFO_NAMESPACE}}}uri"
                    )
                    if conferenceURIElement.text is None:
                        logger.warning(
                            "Could not find text in uri entry, uri is expected"
                        )
                        raise HTTPException(
                            detail="Could not find text in uri entry, uri is expected",
                            status_code=400,
                        )
                    logger.info(conferenceURIElement)
                    logger.info(conferenceURIElement.text)
                    uri = conferenceURIElement.text

            # --- Get conference start time, duration and ICS UID
            conferenceTimeElement = confDescriptionInformation.find(
                f"{{{XCON_NAMESPACE}}}conference-time"
            )
            if conferenceTimeElement is not None:
                conferenceTimeEntryElements = conferenceTimeElement.findall(
                    f"{{{XCON_NAMESPACE}}}entry"
                )
                if (
                    len(conferenceTimeEntryElements) != 1
                ):  # Conference time should have only one entry
                    logger.warning(
                        f"conference-time should have only one entry, {len(conferenceTimeEntryElements)} entry find"
                    )
                    raise HTTPException(
                        detail=f"conference-time should have only one entry, {len(conferenceTimeEntryElements)} entry find",
                        status_code=400,
                    )
                conferenceTimeEntryBaseElement = findUniqueXMLNotNullElement(
                    conferenceTimeEntryElements[0], f"{{{XCON_NAMESPACE}}}base"
                )
                if conferenceTimeEntryBaseElement.text is None:
                    logger.warning(
                        "Could not find text in base entry, icalendar text element is required"
                    )
                    raise HTTPException(
                        detail="Could not find text in base entry, icalendar text element is required",
                        status_code=400,
                    )
                # TODO remove unnecessary whitespace
                # Convert founded text to icalendar element
                conferenceTimeICalendar = conferenceTimeEntryBaseElement.text
                try:
                    calendarInstance = icalendar.Calendar.from_ical(
                        conferenceTimeICalendar
                    )
                except Exception as e:
                    logger.warning(
                        f"entry for datetime could not be converted to an icalendar element: {e}"
                    )
                    raise HTTPException(
                        detail="entry for datetime could not be converted to an icalendar element",
                        status_code=400,
                    ) from e
                if not isinstance(calendarInstance, icalendar.Calendar):
                    logger.warning(
                        "entry for datetime could not be converted to an icalendar element"
                    )
                    raise HTTPException(
                        detail="entry for datetime could not be converted to an icalendar element",
                        status_code=400,
                    )
                if calendarInstance.is_empty():
                    logger.warning("founded icalendar element is empty")
                    raise HTTPException(
                        detail="founded icalendar element is empty", status_code=400
                    )
                try:
                    # Read calendar to find values
                    startDate: Union[float, None] = None
                    endDate: Union[float, None] = None
                    delta: Union[datetime.timedelta, None] = None
                    for component in calendarInstance.walk():
                        if component.name == "VEVENT":
                            try:
                                startDate = datetime.datetime.timestamp(
                                    component.decoded("dtstart")
                                )
                            except Exception:
                                pass
                            try:
                                delta = component.decoded("duration")
                            except Exception:
                                pass
                            try:
                                endDate = datetime.datetime.timestamp(
                                    component.decoded("dtend")
                                )
                            except Exception:
                                pass
                            try:
                                icsUID = component.decoded("uid")
                            except Exception:
                                pass
                    if startDate is None:
                        logger.warning("Could not find start date in icalendar element")
                        raise HTTPException(
                            detail="Could not find start date in icalendar element",
                            status_code=400,
                        )
                    if endDate is None and delta is None:
                        logger.warning(
                            "Could not find end date or duration in icalendar element"
                        )
                        raise HTTPException(
                            detail="Could not find start date or duration in icalendar element",
                            status_code=400,
                        )
                    conferenceTime = int(startDate)
                    duration = (
                        int(delta.total_seconds() / 60)
                        if endDate is None
                        else int((endDate - startDate) / 60)
                    )
                except Exception as e:
                    logger.warning("Could not read properly the icalendar content")
                    raise HTTPException(
                        detail="Could not read properly the icalendar content",
                        status_code=400,
                    ) from e

        # --- Get conference participants
        confUsersInformation = confInfo.find(f"{{{INFO_NAMESPACE}}}users")
        if confUsersInformation is not None:
            users = XMLToUsersInfo(confUsersInformation)

        # --- Get conference organizer URI
        for user in users:
            if user.isOrganizer:
                organizer = user.id

    except Exception as exception:
        raise exception

    conferenceInfo = ConferenceInfo(
        confId=confId,
        subject=subject,
        uri=uri,
        organizer=organizer,
        description=description,
        conferenceTime=conferenceTime,
        duration=duration,
        # localAccount=localAccount,
        users=users,
        icsUID=icsUID,
    )
    logger.debug(f"Extract the following Conference Info : {conferenceInfo}")

    return conferenceInfo


# -------------------------------------
# ---  XML -> ConferenceListSearch  ---
# -------------------------------------


def getConferenceListSearchFiltersFromXML(
    xml: LET._Element,
) -> ConferenceListSearchFilters:
    """
    Convert and return a ConferenceListSearch using the information in a XML following the CCMP representation
    Raise a HTTPException if the conversion has failed

    Parameters:
    - xml: The XML with the parent element confsRequest
    - config: The configuration of the application


    Return : the filters to user to find the conference list
    """
    logger.debug("Get the conferenceListSearch from an XML")
    searchTitle: Union[str, None] = None
    searchUserId: Union[str, None] = None
    conferenceListSearch: Union[ConferenceListSearchFilters, None] = None

    try:
        # get the xpaths parameters
        xpathFiltersElements = xml.findall("xpathFilter")
        if len(xpathFiltersElements) > 1:
            logger.warning("Find more that one xpathFilter")
            raise HTTPException(
                detail="Find more that one xpathFilter", status_code=400
            )
        if len(xpathFiltersElements) == 1:
            xpathFilter = xpathFiltersElements[0].text
            if xpathFilter is not None:
                conferenceListSearch = fieldsUtils.getConferenceFiltersFromXpathFilter(
                    xpathFilter
                )
    except Exception as e:
        raise e
    if conferenceListSearch is None:
        conferenceListSearch = ConferenceListSearchFilters(
            searchTitle=searchTitle, searchUserId=searchUserId
        )
    logger.debug(
        f"Extract the following Conference List Search: {conferenceListSearch}"
    )
    return conferenceListSearch


# -------------------------------------
# --- ConferenceInfoSummaryList -> XML ---
# -------------------------------------
def conferenceListToXML(
    conferenceInfoSummaryList: list[ConferenceInfoSummary],
) -> LET._Element:
    """
    Convert and return a XML following the CCMP representation from a list of conferenceInfoSummary elements

    Parameters:
    - conferenceInfoSummaryList: A list of ConferenceInfoSummary object to convert
    - config: The configuration of the application

    Return: The XML in a etree.Element object
    """
    logger.debug("Convert a Conference Info Summary List to an XML Element")

    # --- Create the confsInfo element
    returnElement: LET._Element = LET.Element(f"{{{INFO_NAMESPACE}}}confsInfo")

    for summary in conferenceInfoSummaryList:
        # --- Create entry XML element
        entryElement: LET._Element = LET.SubElement(
            returnElement, f"{{{INFO_NAMESPACE}}}entry"
        )

        # --- Set conference ID
        uriElement = LET.SubElement(entryElement, f"{{{INFO_NAMESPACE}}}uri")
        uriElement.text = summary.confId

    return returnElement


# -------------------------------------
# ---      XML -> CCMPRequest       ---
# -------------------------------------
def getCCMPRequestFromXML(xml: LET._Element) -> CCMPRequest:
    """
    Convert and return a CCMPRequest using the information in a XML following the CCMP representation
    Raise a HTTPException if the conversion has failed

    Parameters:
    - xml : The XML with the parent element ccmpRequest (generally the body of the request that have been parsed)
    - config: The configuration of the application

    Return: A CCMPRequest object
    """
    logger.debug("Convert the XML Element to a CCMP Request Object")

    typeOfRequest: CCMPRequestType
    operation: Union[CCMPOperation, None]
    subject: Union[LET._Element, None]
    confUserId: Union[str, None]
    confObjId: Union[str, None]
    conferencePassword: Union[str, None]
    request: Union[LET._Element, None] = None

    try:
        ccmpRequest = findUniqueXMLNotNullElement(xml, "ccmpRequest")

        # --- Get the conference user ID
        confUserIdElement = ccmpRequest.find("confUserID")
        confUserId = (
            confUserIdElement.text
            if (confUserIdElement is not None and confUserIdElement.text is not None)
            else None
        )

        # --- Get the conference object ID
        confObjIdElement = ccmpRequest.find("confObjID")
        confObjId = (
            confObjIdElement.text
            if (confObjIdElement is not None and confObjIdElement.text is not None)
            else None
        )

        # --- Get the operation
        operationElement = ccmpRequest.find("operation")
        potentialOperation = (
            operationElement.text
            if operationElement is not None and operationElement.text
            else None
        )

        if potentialOperation is not None and potentialOperation not in [
            member.value for member in CCMPOperation
        ]:  # Check operation is good type
            logger.warning("Operation is not correct")
            raise HTTPException(detail="Operation is not correct", status_code=400)

        operation = (
            None if potentialOperation is None else CCMPOperation(potentialOperation)
        )

        # --- Get the subject
        subject = ccmpRequest.find("subject")

        # --- Get the conference password
        conferencePasswordElement = ccmpRequest.find("conference-password")
        conferencePassword = (
            conferencePasswordElement.text
            if conferencePasswordElement is not None
            else None
        )

        # --- Get the request
        # Find request
        requestsTuple: list[tuple[CCMPRequestType, LET._Element]] = []
        for requestType in CCMPRequestType:
            requestElement = ccmpRequest.find(
                f"{{{CCMP_NAMESPACE}}}{requestType.value}"
            )
            if requestElement is not None:
                requestsTuple.append((requestType, requestElement))
        if len(requestsTuple) > 1:  # A CCMP Request should have maximum one request
            logger.warning(
                "Could not find a unique ccmp request element in the xml body"
            )
            raise HTTPException(
                detail="Could not find a unique ccmp request element in the xml body",
                status_code=400,
            )

        requestTypeString = getXMLNotNullAttribute(
            ccmpRequest, f"{{{XSI_NAMESPACE}}}type"
        ).split(":")[1]
        if requestTypeString not in CCMPRequestTypeAttribute.values():
            logger.warning("Could not resolve the xsi:type request")
            raise HTTPException(
                detail="Could not resolve the xsi:type request", status_code=400
            )
        typeOfRequest = CCMPRequestTypeAttribute.getReverse(requestTypeString)
        if len(requestsTuple) == 1:
            if requestsTuple[0][0] != typeOfRequest:
                logger.warning(
                    "type of request defined in xsi:type does not correspond to the one find in the 'ccmpRequest' element"
                )
                raise HTTPException(
                    detail="type of request defined in xsi:type does not correspond to the one find in the 'ccmpRequest' element",
                    status_code=400,
                )
            request = requestsTuple[0][1]

    except Exception as exception:
        raise exception

    ccmpRequest = CCMPRequest(
        typeOfRequest=typeOfRequest,
        operation=operation,
        subject=subject,
        confUserId=confUserId,
        confObjId=confObjId,
        conferencePassword=conferencePassword,
        request=request,
    )

    logger.debug(f"Extract the following CCMP Request : {ccmpRequest}")
    return ccmpRequest


# -------------------------------------
# ---      Body -> CCMPRequest      ---
# -------------------------------------


async def get_ccmp_request_from_request(request: Request) -> CCMPRequest:
    try:
        # --- Get body content
        body = await request.body()
        logger.info(f"Request body : {body}")
        body = re.sub(r"<\?xml.*\?>", "", body.decode("utf-8"))

        try:
            ccmpRequestXML = LET.fromstring(body)
        except Exception as e:
            logger.warning(
                f"The request body could not be converted to an lxml.etree element, {e}"
            )
            raise HTTPCCMPException(
                detail="Could not convert request body to a valid xml element",
                status_code=422,
            ) from e

        # --- Check request with XSD Schema
        xmlChecker = XMLChecker()
        checkXMLRequest = xmlChecker.check_xml_etree(ccmpRequestXML)
        if not checkXMLRequest[0]:
            logger.warning(
                f"XML does not satisfy the the XSD schema. Errors : {checkXMLRequest[1]}"
            )
            raise HTTPCCMPException(
                detail=f"XML in the body request is not a validate CCMP (cf RFC6503):\n {checkXMLRequest[1]}",
                status_code=400,
            )

        # --- Process the request and get the response
        ccmpRequest = getCCMPRequestFromXML(ccmpRequestXML)
        return ccmpRequest
    except HTTPCCMPException as e:
        raise e
    except Exception as e:
        status_code = e.status_code if isinstance(e, HTTPException) else 500
        logger.error(e)
        detail = e.detail if isinstance(e, HTTPException) else "Internal Server Error"
        ccmpResponse = CCMPResponse(
            confUserID=None,
            responseCode=status_code,
            typeOfRequest=None,
            responseString=detail,
            operation=None,
            confObjID=None,
        )
        raise HTTPCCMPException(status_code, ccmpResponse) from e


# -------------------------------------
# ---      CCMPResponse -> XML      ---
# -------------------------------------
def getXMLFromCCMPResponse(ccmpResponse: CCMPResponse) -> LET._Element:
    """
    Convert and return a XML following the CCMP representation from a CCMPResponse

    Parameters:
    - ccmpResponse : The CCMPResponse object to convert
    - config: The configuration of the application

    Return: The XML in a etree.Element object
    """
    logger.debug("Create an XML Element from a ccmpResponse")
    # --- Create the ccmpResponse Element with the namespaces
    res = LET.Element(
        f"{{{CCMP_NAMESPACE}}}ccmpResponse",
        nsmap={"ccmp": CCMP_NAMESPACE, "info": INFO_NAMESPACE, "xcon": XCON_NAMESPACE},
    )
    ccmpResponseElement = LET.SubElement(
        res, "ccmpResponse", nsmap={"xsi": XSI_NAMESPACE}
    )
    if ccmpResponse.typeOfRequest is not None:
        responseTypeAttribute = CCMPResponseTypeAttribute.get(
            ccmpResponse.typeOfRequest
        )
        if responseTypeAttribute is not None:
            ccmpResponseElement.set(f"{{{XSI_NAMESPACE}}}type", responseTypeAttribute)

    # --- Conf user ID
    if ccmpResponse.confUserID:
        confUserIDElement = LET.SubElement(ccmpResponseElement, "confUserID")
        confUserIDElement.text = (
            ccmpResponse.confUserID if ccmpResponse.confUserID else None
        )
    # --- Conf object ID
    if ccmpResponse.confObjID is not None:
        confObjIDElement = LET.SubElement(ccmpResponseElement, "confObjID")
        confObjIDElement.text = (
            ccmpResponse.confObjID if ccmpResponse.confObjID else None
        )
    # --- Operation
    if ccmpResponse.operation is not None:
        operationElement = LET.SubElement(ccmpResponseElement, "operation")
        operationElement.text = ccmpResponse.operation
    # --- Response code
    responseCodeElement = LET.SubElement(ccmpResponseElement, "response-code")
    responseCodeElement.text = str(ccmpResponse.responseCode)
    # --- Response string
    if ccmpResponse.responseString is not None:
        responseStringElement = LET.SubElement(ccmpResponseElement, "response-string")
        responseStringElement.text = ccmpResponse.responseString
    # --- Version
    if ccmpResponse.version is not None:
        versionElement = LET.SubElement(ccmpResponseElement, "version")
        versionElement.text = str(ccmpResponse.version)
    # --- Response
    if ccmpResponse.response is not None:
        try:
            ccmpResponseElement.append(ccmpResponse.response)
        except Exception as e:
            raise e

    logger.debug(f"Generated XML Element: {ccmpResponse}")

    return res


# -------------------------------------
# ---             Utils             ---
# -------------------------------------
def getXMLNotNullAttribute(element: LET._Element, attributeName: str) -> str:
    """
    Get the attribute value of an XML element specified by its name
    Raise a HTTPException if attribute is not find

    Parameters:
    - element: XML element where to find the attribute
    - attributeName: Name of the attribute to find

    Return: The value of the attribute
    """
    attribute = element.get(attributeName)
    if not attribute:
        raise HTTPException(
            detail=f"Could not find '{attributeName}' attribute in '{element.tag}'",
            status_code=400,
        )
    return attribute


def findUniqueXMLNotNullElement(
    parentElement: LET._Element, elementName: str
) -> LET._Element:
    """
    Find the first XML element child of an XML element specified by its name
    Raise a HTTPException if the child is not find

    Parameters:
    - parentElement: XML element where to find the children
    - elementName: Name of the element to find

    Return: The XML child element
    """
    element = parentElement.findall(elementName)
    if len(element) == 0:
        logger.warning(
            f"Could not find '{elementName}' element in '{parentElement.tag}'"
        )
        raise HTTPException(
            detail=f"Could not find '{elementName}' element in '{parentElement.tag}'",
            status_code=400,
        )
    elif len(element) > 1:
        logger.warning(
            f"Could not find a unique '{elementName}' element in '{parentElement.tag}'"
        )
        raise HTTPException(
            detail=f"Could not find a unique '{elementName}' element in '{parentElement.tag}'",
            status_code=400,
        )
    return element[0]
