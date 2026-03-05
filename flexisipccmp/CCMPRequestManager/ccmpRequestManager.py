# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Union
from fastapi import HTTPException
from lxml import etree as LET
from flexisipccmp.CCMPRequestManager.ccmpRequest import (
    CCMPOperation,
    CCMPRequest,
    CCMPRequestType,
    CCMPResponse,
)
from flexisipccmp.Conference.Conference import (
    ConferenceInfo,
    ConferenceListSearchFilters,
    UserInfo,
)
from flexisipccmp.ConferenceManager.ConferenceManager import (
    createConference,
    createConferenceUser,
    deleteConference,
    deleteConferenceUser,
    getConferenceList,
    getConferenceUser,
    getConferenceUsersList,
    updateConference,
    updateConferenceUser,
    updateConferenceUsersList,
)
from flexisipccmp.Utils.XML_Convertor import (
    CCMP_NAMESPACE,
    XMLToConferenceInfo,
    XMLToUserInfo,
    XMLToUsersInfo,
    conferenceInfoToXML,
    conferenceListToXML,
    getConferenceListSearchFiltersFromXML,
    participantInfoToXML,
    participantsInfoToXML,
)
from flexisipccmp.ConferenceManager.ConferenceManager import getConference
from flexisipccmp.LinphoneSDKManager.LinphoneCoreManager import SDKCoreManager
import logging

logger = logging.getLogger(__name__)

"""
Description of the CCMPRequest representation.
If a request is in the dict, the request is implemented. If not, the request is not in the dict
- key : The CCMPRequestType
- value : The operations implemented : an array of CCMPOperation if the request need to have operations, None if no request do not need operation
"""
IMPLEMENTED_REQUEST: dict[CCMPRequestType, Union[list[CCMPOperation], None]] = {
    CCMPRequestType.confRequest: [
        CCMPOperation.retrieve,
        CCMPOperation.create,
        CCMPOperation.update,
        CCMPOperation.delete,
    ],
    CCMPRequestType.confsRequest: None,
    CCMPRequestType.userRequest: [
        CCMPOperation.retrieve,
        CCMPOperation.create,
        CCMPOperation.update,
        CCMPOperation.delete,
    ],
    CCMPRequestType.usersRequest: [CCMPOperation.retrieve, CCMPOperation.update],
    CCMPRequestType.optionsRequest: None,
}


async def processCCMPRequest(
    ccmpRequest: CCMPRequest, coreManager: SDKCoreManager
) -> CCMPResponse:
    """
    Process a CCMP Request with an xmlBody

    Parameters:
    - ccmpRequest: an object representation of the CCMP Request

    Return: A CCMP Response

    Raise: An HTTP Exception or an Exception if the operation could not be done successfully
    """
    logger.info(
        f"Process the ccmp Request {ccmpRequest}, with the type {ccmpRequest.typeOfRequest}"
    )
    try:
        # Choose witch operation do following the request type
        if ccmpRequest.typeOfRequest == CCMPRequestType.confRequest:
            # --- confRequest
            if ccmpRequest.request is None:
                logger.warning("Request is None")
                raise HTTPException(detail="Request founded is None", status_code=400)
            confInfoElement = ccmpRequest.request.find("confInfo")
            confInfo: Union[ConferenceInfo, None] = None
            # Choose witch operation do following the operation type
            if ccmpRequest.operation is None:  # Need an operation for this request type
                logger.warning("confRequest should have an operation")
                raise HTTPException(
                    detail="confRequest should have an operation", status_code=400
                )

            elif ccmpRequest.operation == CCMPOperation.create:  # Creation operation
                logger.debug("CCMP Operation is create conference")
                confInfo = (
                    None
                    if confInfoElement is None
                    else XMLToConferenceInfo(confInfoElement)
                )
                confInfoResponse = await createConference(
                    confInfo, ccmpRequest.confObjId, ccmpRequest.confUserId, coreManager
                )
                confIdResponse = confInfoResponse.confId
                confResponse = LET.Element(f"{{{CCMP_NAMESPACE}}}confResponse")
                confResponse.append(
                    conferenceInfoToXML(confInfoResponse, ccmpRequest.operation)
                )
                return CCMPResponse(
                    confUserID=ccmpRequest.confUserId,
                    responseCode=200,
                    typeOfRequest=ccmpRequest.typeOfRequest,
                    confObjID=confIdResponse,
                    operation=ccmpRequest.operation,
                    response=confResponse,
                    version=1,
                )

            elif ccmpRequest.operation == CCMPOperation.retrieve:  # Retrieve operation
                logger.info("CCMP Operation is retrieve conference")
                confInfo = getConference(
                    ccmpRequest.confObjId, ccmpRequest.confUserId, coreManager
                )
                confResponse = LET.Element(f"{{{CCMP_NAMESPACE}}}confResponse")
                confResponse.append(
                    conferenceInfoToXML(confInfo, ccmpRequest.operation)
                )
                return CCMPResponse(
                    confUserID=ccmpRequest.confUserId,
                    responseCode=200,
                    typeOfRequest=ccmpRequest.typeOfRequest,
                    confObjID=ccmpRequest.confObjId,
                    operation=ccmpRequest.operation,
                    response=confResponse,
                    version=1,
                )

            elif ccmpRequest.operation == CCMPOperation.delete:  # Delete operation
                logger.info("CCMP Operation is delete conference")
                await deleteConference(
                    ccmpRequest.confObjId, ccmpRequest.confUserId, coreManager
                )
                confResponse = LET.Element(f"{{{CCMP_NAMESPACE}}}confResponse")
                return CCMPResponse(
                    confUserID=ccmpRequest.confUserId,
                    responseCode=200,
                    typeOfRequest=ccmpRequest.typeOfRequest,
                    confObjID=ccmpRequest.confObjId,
                    operation=ccmpRequest.operation,
                    response=confResponse,
                )

            elif ccmpRequest.operation == CCMPOperation.update:  # Update operation
                logger.info("CCMP Operation is update conference")
                confInfo = (
                    None
                    if confInfoElement is None
                    else XMLToConferenceInfo(confInfoElement)
                )
                confInfoResponse = await updateConference(
                    confInfo, ccmpRequest.confObjId, ccmpRequest.confUserId, coreManager
                )
                confResponse = LET.Element(f"{{{CCMP_NAMESPACE}}}confResponse")
                confResponse.append(
                    conferenceInfoToXML(confInfoResponse, ccmpRequest.operation)
                )
                return CCMPResponse(
                    confUserID=ccmpRequest.confUserId,
                    responseCode=200,
                    typeOfRequest=ccmpRequest.typeOfRequest,
                    confObjID=ccmpRequest.confObjId,
                    operation=ccmpRequest.operation,
                    response=confResponse,
                    version=1,
                )
            else:
                error_detail = f"Operation {ccmpRequest.operation} of {ccmpRequest.typeOfRequest} not implemented"
                logger.warning(error_detail)
                raise HTTPException(
                    detail=error_detail,
                    status_code=501,
                )

        # --- confsRequest

        elif ccmpRequest.typeOfRequest == CCMPRequestType.confsRequest:
            logger.info("Request type is confsRequest")
            if ccmpRequest.operation is not None:
                logger.warning("No operation is expected for a confsRequest operation")
                raise HTTPException(
                    detail="No operation is expected for a confsRequest operation",
                    status_code=400,
                )
            if ccmpRequest.request is None:
                logger.warning("Request is None")
                raise HTTPException(detail="Request founded is None", status_code=400)
            filters: ConferenceListSearchFilters = (
                getConferenceListSearchFiltersFromXML(ccmpRequest.request)
            )
            confListResponse = getConferenceList(
                filters, ccmpRequest.confObjId, ccmpRequest.confUserId, coreManager
            )
            confsResponse = LET.Element(f"{{{CCMP_NAMESPACE}}}confsResponse")
            confsResponse.append(conferenceListToXML(confListResponse))

            return CCMPResponse(
                confUserID=ccmpRequest.confUserId,
                responseCode=200,
                typeOfRequest=ccmpRequest.typeOfRequest,
                confObjID=ccmpRequest.confObjId,
                operation=ccmpRequest.operation,
                response=confsResponse,
            )

        # --- userRequest

        elif ccmpRequest.typeOfRequest == CCMPRequestType.userRequest:
            logger.info("Request type is userRequest")
            if ccmpRequest.request is None:
                logger.warning("Request is None")
                raise HTTPException(detail="Request founded is None", status_code=400)
            confUserInfoElement = ccmpRequest.request.find("userInfo")
            userInfo: Union[UserInfo, None] = (
                None
                if confUserInfoElement is None
                else XMLToUserInfo(confUserInfoElement)
            )
            # Choose witch operation do following the operation type
            if ccmpRequest.operation is None:  # Need an operation for this request type
                logger.warning("userRequest should have an operation")
                raise HTTPException(
                    detail="userRequest should have an operation", status_code=400
                )

            elif ccmpRequest.operation == CCMPOperation.create:  # Create operation
                await createConferenceUser(
                    userInfo, ccmpRequest.confObjId, ccmpRequest.confUserId, coreManager
                )

                userResponse = LET.Element(f"{{{CCMP_NAMESPACE}}}userResponse")
                return CCMPResponse(
                    confUserID=ccmpRequest.confUserId,
                    responseCode=200,
                    typeOfRequest=ccmpRequest.typeOfRequest,
                    confObjID=ccmpRequest.confObjId,
                    operation=ccmpRequest.operation,
                    response=userResponse,
                    version=1,
                )

            elif ccmpRequest.operation == CCMPOperation.retrieve:  # Retrieve operation
                userInfoReturn = getConferenceUser(
                    userInfo, ccmpRequest.confObjId, ccmpRequest.confUserId, coreManager
                )
                userResponse = LET.Element(f"{{{CCMP_NAMESPACE}}}userResponse")
                userResponse.append(participantInfoToXML(userInfoReturn))
                return CCMPResponse(
                    confUserID=ccmpRequest.confUserId,
                    responseCode=200,
                    typeOfRequest=ccmpRequest.typeOfRequest,
                    confObjID=ccmpRequest.confObjId,
                    operation=ccmpRequest.operation,
                    response=userResponse,
                    version=1,
                )

            elif ccmpRequest.operation == CCMPOperation.update:  # Update operation
                if userInfo is None:
                    logger.warning(
                        "Cannot perform update user request without UserInfo Element"
                    )
                    raise HTTPException(
                        detail="Cannot perform update user request without UserInfo Element",
                        status_code=400,
                    )
                await updateConferenceUser(
                    userInfo, ccmpRequest.confObjId, ccmpRequest.confUserId, coreManager
                )
                userResponse = LET.Element(f"{{{CCMP_NAMESPACE}}}userResponse")
                return CCMPResponse(
                    confUserID=ccmpRequest.confUserId,
                    responseCode=200,
                    typeOfRequest=ccmpRequest.typeOfRequest,
                    confObjID=ccmpRequest.confObjId,
                    operation=ccmpRequest.operation,
                    response=userResponse,
                    version=1,
                )

            elif ccmpRequest.operation == CCMPOperation.delete:  # Delete operation
                await deleteConferenceUser(
                    userInfo, ccmpRequest.confObjId, ccmpRequest.confUserId, coreManager
                )
                userResponse = LET.Element(f"{{{CCMP_NAMESPACE}}}userResponse")
                return CCMPResponse(
                    confUserID=ccmpRequest.confUserId,
                    responseCode=200,
                    typeOfRequest=ccmpRequest.typeOfRequest,
                    confObjID=ccmpRequest.confObjId,
                    operation=ccmpRequest.operation,
                    response=userResponse,
                    version=1,
                )
            else:
                error_detail = f"Operation {ccmpRequest.operation} of {ccmpRequest.typeOfRequest} not implemented"
                logger.warning(error_detail)
                raise HTTPException(
                    detail=error_detail,
                    status_code=501,
                )

        # --- usersRequest

        elif ccmpRequest.typeOfRequest == CCMPRequestType.usersRequest:
            logger.info("Request type is usersRequest")
            if ccmpRequest.request is None:
                logger.warning("Request is None")
                raise HTTPException(detail="Request founded is None", status_code=400)
            confUsersInfoElement = ccmpRequest.request.find("usersInfo")
            usersInfo: Union[list[UserInfo], None] = None
            # Choose witch operation do following the operation type
            if ccmpRequest.operation is None:  # Need an operation for this request type
                logger.warning("usersRequest should have an operation")
                raise HTTPException(
                    detail="usersRequest should have an operation", status_code=400
                )

            elif ccmpRequest.operation == CCMPOperation.create:  # Create operation
                logger.warning("create is not a permitted operation for usersRequest")
                raise HTTPException(
                    detail="create is not a permitted operation for usersRequest",
                    status_code=403,
                )

            elif ccmpRequest.operation == CCMPOperation.delete:  # Delete operation
                logger.warning("delete is not a permitted operation for usersRequest")
                raise HTTPException(
                    detail="delete is not a permitted operation for usersRequest",
                    status_code=403,
                )

            elif ccmpRequest.operation == CCMPOperation.retrieve:  # Retrieve operation
                logger.info("CCMP Operation is retrieve conference")
                if confUsersInfoElement is not None:
                    logger.warning(
                        "UsersInfo element is unexpected with a retrieve operation usersRequest"
                    )
                    raise HTTPException(
                        detail="UsersInfo element is unexpected with a retrieve operation usersRequest",
                        status_code=400,
                    )
                usersInfoReturn: list[UserInfo] = getConferenceUsersList(
                    ccmpRequest.confObjId, ccmpRequest.confUserId, coreManager
                )

                usersResponse = LET.Element(f"{{{CCMP_NAMESPACE}}}usersResponse")
                usersResponse.append(participantsInfoToXML(usersInfoReturn))
                return CCMPResponse(
                    confUserID=ccmpRequest.confUserId,
                    responseCode=200,
                    typeOfRequest=ccmpRequest.typeOfRequest,
                    confObjID=ccmpRequest.confObjId,
                    operation=ccmpRequest.operation,
                    response=usersResponse,
                    version=1,
                )

            elif ccmpRequest.operation == CCMPOperation.update:  # Update operation
                if confUsersInfoElement is None:
                    logger.warning(
                        "UsersInfo element is expected with an update operation usersRequest"
                    )
                    raise HTTPException(
                        detail="UsersInfo element is expected with an update operation usersRequest",
                        status_code=400,
                    )
                usersInfo = XMLToUsersInfo(confUsersInfoElement)
                await updateConferenceUsersList(
                    usersInfo,
                    ccmpRequest.confObjId,
                    ccmpRequest.confUserId,
                    coreManager,
                )

                usersResponse = LET.Element(f"{{{CCMP_NAMESPACE}}}usersResponse")
                return CCMPResponse(
                    confUserID=ccmpRequest.confUserId,
                    responseCode=200,
                    typeOfRequest=ccmpRequest.typeOfRequest,
                    confObjID=ccmpRequest.confObjId,
                    operation=ccmpRequest.operation,
                    response=usersResponse,
                    version=1,
                )
            else:
                error_detail = f"Operation {ccmpRequest.operation} of {ccmpRequest.typeOfRequest} not implemented"
                logger.warning(error_detail)
                raise HTTPException(
                    detail=error_detail,
                    status_code=501,
                )

        # --- optionsRequest

        elif ccmpRequest.typeOfRequest == CCMPRequestType.optionsRequest:
            logger.info("Request type is option")
            if ccmpRequest.confUserId is None:
                logger.warning("Could not get options without 'confUserId'")
                raise HTTPException(
                    detail="Could not get options without 'confUserId'", status_code=400
                )
            if ccmpRequest.operation is not None:
                logger.warning("Could not get options without 'operation'")
                raise HTTPException(
                    detail="OptionRequest should not have an operation defined",
                    status_code=400,
                )
            optionsResponse = generateOptionsResponse()
            return CCMPResponse(
                confUserID=ccmpRequest.confUserId,
                responseCode=200,
                typeOfRequest=ccmpRequest.typeOfRequest,
                response=optionsResponse,
            )

        else:  # Request type not implemented
            logger.warning(
                f"Type {ccmpRequest.typeOfRequest} does not match an implemented operation"
            )
            raise HTTPException(
                detail=f"request type {ccmpRequest.typeOfRequest.name} not implemented",
                status_code=501,
            )

    except Exception as exception:
        logger.warning(f"error while processing processCCMPRequest : {exception}")
        raise exception


def generateOptionsResponse() -> LET._Element:
    """
    Generate the XML Response for a CCMP optionsRequest

    Return: The XML in a etree.Element object
    """
    logger.info(
        f"Generate CCMP options response with the following implemented requests: {IMPLEMENTED_REQUEST}"
    )
    optionsResponse = LET.Element(f"{{{CCMP_NAMESPACE}}}confResponse")
    optionsElement = LET.SubElement(optionsResponse, "options")
    standardMessageListElement = LET.SubElement(optionsElement, "standard-message-list")
    LET.SubElement(optionsElement, "extended-message-list")
    for key in CCMPRequestType:
        if key != CCMPRequestType.extendedRequest and key in IMPLEMENTED_REQUEST:
            standardMessageElement = LET.SubElement(
                standardMessageListElement, "standardMessage"
            )
            standardMessageNameElement = LET.SubElement(standardMessageElement, "name")
            standardMessageNameElement.text = key.name
            operations = IMPLEMENTED_REQUEST[key]
            if operations is not None:
                standardMessageOperationsElement = LET.SubElement(
                    standardMessageElement, "operations"
                )
                for operation in operations:
                    standardMessageOperationElement = LET.SubElement(
                        standardMessageOperationsElement, "operation"
                    )
                    standardMessageOperationElement.text = operation.name
    return optionsResponse
