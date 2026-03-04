# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Union
from fastapi import HTTPException
from collections import Counter
from flexisipccmp.Utils.FieldsUtils import CONF_ID_REGEXP, USER_ID_REGEXP, fieldsUtils
from flexisipccmp.Conference.Conference import (
    ConferenceInfo,
    ConferenceInfoSummary,
    ConferenceListSearchFilters,
    UserInfo,
)
from flexisipccmp.LinphoneSDKManager.LinphoneCoreManager import SDKCoreManager
import logging

logger = logging.getLogger(__name__)

# ------------------------------
# --------- Conference ---------
# ------------------------------


ERROR_CONFOBJID_NULL = "confObjID could not be None"
ERROR_CONFOBJID_NOT_NULL = "confObjID should be None"
ERROR_CONFOBJID_NOT_REGEXP = f"confObjID is not matching the regexp {CONF_ID_REGEXP}"
ERROR_CONFOBJID_COULD_NOT_AUTOGENERATE = "ConfObjID could not be an autogenerate value"

ERROR_CONFUSERID_NULL = "confUserID could not be None"
ERROR_CONFUSERID_NOT_NULL = "confUserID should be None"
ERROR_CONFUSERID_NOT_REGEXP = f"confUserID is not matching the regexp {USER_ID_REGEXP}"
ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE = (
    "ConfUserID could not be an autogenerate value"
)

ERROR_USERINFO_URI_NOT_REGEXP = (
    f"URI of userInfo is not matching the regexp {USER_ID_REGEXP}"
)
ERROR_USERINFO_URI_COULD_NOT_AUTOGENERATE = (
    "URI of userInfo could not be an autogenerate value"
)


async def createConference(
    confInfo: Union[ConferenceInfo, None],
    confObjId: Union[str, None],
    confUserId: Union[str, None],
    coreManager: SDKCoreManager,
) -> ConferenceInfo:
    """
    Create a conference in the conference manager.
    Choose witch creation do operation according to parameters

    Parameters:
    - confInfo: (Optional) The conference information
    - confObjId: (Optional) ID of the conference to clone
    - confUserId: (Optional) ID of the user that want to perform the action
    - coreManager: The coreManager with its Linphone Core that will be used to perform the action
    - config: configuration of the application

    Return: The conference information object created

    Raise: HTTPException or Exception if action could not be performed successfully
    """
    logger.debug(
        f"Create a conference with confObjId='{confObjId}'; confUserId='{confUserId}'; confInfo={confInfo}"
    )
    try:
        # --- Check fields
        if confObjId is not None:
            if fieldsUtils.isAutoGenerateXCONObjID(confObjId):
                logger.warning(ERROR_CONFOBJID_COULD_NOT_AUTOGENERATE)
                raise HTTPException(
                    detail=ERROR_CONFOBJID_COULD_NOT_AUTOGENERATE, status_code=400
                )

            if not fieldsUtils.checkXCONObjID(confObjId):
                logger.warning(ERROR_CONFOBJID_NOT_REGEXP)
                raise HTTPException(detail=ERROR_CONFOBJID_NOT_REGEXP, status_code=400)

        if confUserId is not None:
            if fieldsUtils.isAutoGenerateXCONUserID(confUserId):
                logger.warning(ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE)
                raise HTTPException(
                    detail=ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE, status_code=400
                )

            if not fieldsUtils.checkXCONUserID(confUserId):
                logger.warning(ERROR_CONFUSERID_NOT_REGEXP)
                raise HTTPException(detail=ERROR_CONFUSERID_NOT_REGEXP, status_code=400)

        if confInfo:
            if confInfo.subject is None or not confInfo.subject:
                logger.warning(
                    "subject is required to create a conference but is empty or missing"
                )
                raise HTTPException(
                    detail="subject is required to create a conference but is empty or missing",
                    status_code=400,
                )

            if confInfo.organizer is not None and confInfo.organizer != confUserId:
                logger.warning(
                    "organizer of the conference should be the same user as confUserID"
                )
                raise HTTPException(
                    detail=f"organizer of the conference '{confInfo.organizer}' should be the same user as confUserID '{confUserId}'",
                    status_code=400,
                )

            if confInfo.conferenceTime is None:
                logger.warning(
                    "startTime is required to create a conference but is empty"
                )
                raise HTTPException(
                    detail="startTime is required to create a conference but is empty",
                    status_code=400,
                )

            if confInfo.duration is None:
                logger.warning(
                    "duration is required to create a conference but is empty"
                )
                raise HTTPException(
                    detail="duration is required to create a conference but is empty",
                    status_code=400,
                )

            if confInfo.duration < 0:
                logger.warning(
                    f"Refuse to create a conference with a negative duration: {confInfo.duration}"
                )
                raise HTTPException(
                    detail="Could not create a conf with a negative duration",
                    status_code=400,
                )

            if len(confInfo.users) == 0:
                logger.warning("Refuse to create a conference without user")
                raise HTTPException(
                    detail="Could not create a conference without user", status_code=400
                )

            has_same_user = has_multiple_time_same_user(confInfo.users)
            if has_same_user is not None:
                logger.warning(
                    "Could not create the conference because found user '%s' multiple time",
                    has_same_user,
                )
                raise HTTPException(
                    detail="Could not create the conference with multiple time same user",
                    status_code=400,
                )

        if confUserId is None:
            logger.warning("No confUserId was given to create the conference")
            raise HTTPException(
                detail="Could not create a conf element without 'confUserId'",
                status_code=400,
            )

        # --- Process action
        # Choose witch operation perform
        if confInfo is not None and confObjId is None:
            # Implicit cloning
            # Check fields
            if not confInfo.confId:
                logger.warning("ConfInfo should have an autogenerate xcon-objid")
                raise HTTPException(
                    detail="ConfInfo should have an autogenerate xcon-objid",
                    status_code=400,
                )
            if not fieldsUtils.isAutoGenerateXCONObjID(confInfo.confId):
                logger.warning("ConfInfo xcon obj ID should be an autogenerate value")
                raise HTTPException(
                    detail="ConfInfo xcon obj ID should be an autogenerate value",
                    status_code=400,
                )
            return await coreManager.createConferenceViaImplicitCloning(
                confInfo, confUserId
            )
        elif confInfo is None and confObjId is None:
            # Cloning default blueprint
            return coreManager.createConferenceViaCloningDefaultBlueprint()
        elif confInfo is None and confObjId is not None:
            # Explicit cloning (existing conference or blueprint)
            return coreManager.createConferenceViaExplicitCloning()
        else:
            logger.warning(
                f"Creation could not be performed with the combination of confObjId='{confObjId}' and confInfo='{confInfo}'"
            )
            raise HTTPException(
                detail="Could not perform creation : operation does not have the correct combination of confInfo and confObj. See RFC6503",
                status_code=400,
            )

    except Exception as e:
        logger.error("Error while createConference : {0}".format(e))
        raise e


def getConference(
    confObjId: Union[str, None],
    confUserId: Union[str, None],
    coreManager: SDKCoreManager,
) -> ConferenceInfo:
    """
    Get a conference from the conference manager

    Parameters:
    - confObjId: (Optional) ID that refer the conference to retrieve
    - confUserId: (Optional) ID of the user that want to perform the action
    - coreManager: The coreManager with its Linphone Core that will be used to perform the action
    - config: configuration of the application

    Return: Conference information of the founded conference

    Raise: HTTPException or Exception if action could not be performed successfully
    """
    logger.debug(
        f"Retrieve a conference with confObjId='{confObjId}'; confUserId='{confUserId}'"
    )
    try:
        # --- Check fields
        if confObjId is None:
            logger.warning(ERROR_CONFOBJID_NULL)
            raise HTTPException(
                detail=ERROR_CONFOBJID_NULL,
                status_code=400,
            )
        else:
            if fieldsUtils.isAutoGenerateXCONObjID(confObjId):
                logger.warning(ERROR_CONFOBJID_COULD_NOT_AUTOGENERATE)
                raise HTTPException(
                    detail=ERROR_CONFOBJID_COULD_NOT_AUTOGENERATE, status_code=400
                )
            if not fieldsUtils.checkXCONObjID(confObjId):
                logger.warning(ERROR_CONFOBJID_NOT_REGEXP)
                raise HTTPException(detail=ERROR_CONFOBJID_NOT_REGEXP, status_code=400)

        if confUserId is None:
            logger.warning(ERROR_CONFUSERID_NULL)
            raise HTTPException(
                detail=ERROR_CONFUSERID_NULL,
                status_code=400,
            )
        else:
            if fieldsUtils.isAutoGenerateXCONUserID(confUserId):
                logger.warning(ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE)
                raise HTTPException(
                    detail=ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE, status_code=400
                )
            if not fieldsUtils.checkXCONUserID(confUserId):
                logger.warning(ERROR_CONFUSERID_NOT_REGEXP)
                raise HTTPException(detail=ERROR_CONFUSERID_NOT_REGEXP, status_code=400)

        # -- Process action
        return coreManager.getConference(confObjId, confUserId)

    except Exception as e:
        logger.warning("Error while getConference: {0}".format(e))
        raise e


async def deleteConference(
    confObjId: Union[str, None],
    confUserId: Union[str, None],
    coreManager: SDKCoreManager,
) -> None:
    """
    Delete a conference in the conference manager.

    Parameters:
    - confObjId: (Optional) ID that refer the conference to delete
    - confUserId: (Optional) ID of the user that want to perform the action
    - coreManager: The coreManager with its Linphone Core that will be used to perform the action
    - config: configuration of the application

    Raise: HTTPException or Exception if action could not be performed successfully
    """
    logger.debug(
        f"Delete a conference with confObjId='{confObjId}'; confUserId='{confUserId}'"
    )
    try:
        # --- Check fields
        if confObjId is None:
            logger.warning(ERROR_CONFOBJID_NULL)
            raise HTTPException(detail=ERROR_CONFOBJID_NULL, status_code=400)
        else:
            if fieldsUtils.isAutoGenerateXCONObjID(confObjId):
                logger.warning(ERROR_CONFOBJID_COULD_NOT_AUTOGENERATE)
                raise HTTPException(
                    detail=ERROR_CONFOBJID_COULD_NOT_AUTOGENERATE, status_code=400
                )
            if not fieldsUtils.checkXCONObjID(confObjId):
                logger.warning(ERROR_CONFOBJID_NOT_REGEXP)
                raise HTTPException(detail=ERROR_CONFOBJID_NOT_REGEXP, status_code=400)

        if confUserId is None:
            logger.warning(ERROR_CONFUSERID_NULL)
            raise HTTPException(
                detail=ERROR_CONFUSERID_NULL,
                status_code=400,
            )
        else:
            if fieldsUtils.isAutoGenerateXCONUserID(confUserId):
                logger.warning(ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE)
                raise HTTPException(
                    detail=ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE, status_code=400
                )
            if not fieldsUtils.checkXCONUserID(confUserId):
                logger.warning(ERROR_CONFUSERID_NOT_REGEXP)
                raise HTTPException(detail=ERROR_CONFUSERID_NOT_REGEXP, status_code=400)

        # --- Process action
        return await coreManager.deleteConference(confObjId, confUserId)

    except Exception as e:
        logger.error("Error while deleteConference: {0}".format(e))
        raise e


async def updateConference(
    confInfo: Union[ConferenceInfo, None],
    confObjId: Union[str, None],
    confUserId: Union[str, None],
    coreManager: SDKCoreManager,
) -> ConferenceInfo:
    """
    Update a conference in the conference manager.

    Parameters:
    - confInfo: (Optional) information to change in the conference
    - confObjId: (Optional) ID that refer the conference to update
    - confUserId: (Optional) ID of the user that want to perform the action
    - coreManager: The coreManager with its Linphone Core that will be used to perform the action
    - config: configuration of the application

    Return: The information on the conference that has been updated

    Raise: HTTPException or Exception if action could not be performed successfully
    """
    logger.debug(
        f"Update a conference with confObjId='{confObjId}'; confUserId='{confUserId}'; confInfo={confInfo}"
    )
    try:
        # --- Check fields
        if confObjId is None:
            logger.warning(ERROR_CONFOBJID_NULL)
            raise HTTPException(detail=ERROR_CONFOBJID_NULL, status_code=400)
        if fieldsUtils.isAutoGenerateXCONObjID(confObjId):
            logger.warning(ERROR_CONFOBJID_COULD_NOT_AUTOGENERATE)
            raise HTTPException(
                detail=ERROR_CONFOBJID_COULD_NOT_AUTOGENERATE, status_code=400
            )
        if not fieldsUtils.checkXCONObjID(confObjId):
            logger.warning(ERROR_CONFOBJID_NOT_REGEXP)
            raise HTTPException(detail=ERROR_CONFOBJID_NOT_REGEXP, status_code=400)

        if confUserId is None:
            logger.warning(ERROR_CONFUSERID_NULL)
            raise HTTPException(detail=ERROR_CONFUSERID_NULL, status_code=400)
        if fieldsUtils.isAutoGenerateXCONUserID(confUserId):
            logger.warning(ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE)
            raise HTTPException(
                detail=ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE, status_code=400
            )
        if not fieldsUtils.checkXCONUserID(confUserId):
            logger.warning(ERROR_CONFUSERID_NOT_REGEXP)
            raise HTTPException(detail=ERROR_CONFUSERID_NOT_REGEXP, status_code=400)

        if confInfo is None:
            logger.warning("Could not update a conf element without 'confInfo'")
            raise HTTPException(
                detail="Could not update a conf element without 'confInfo'",
                status_code=400,
            )

        if confInfo.confId is None:
            logger.warning(
                "Could not update a conf element without confInfo entity attribute"
            )
            raise HTTPException(
                detail="Could not update a conf element without confInfo entity attribute",
                status_code=400,
            )
        if confInfo.confId != confObjId:
            logger.warning(
                f"ConfObjId '{confObjId}' does not match with confInfo entity attribute '{confInfo.confId}'"
            )
            raise HTTPException(
                detail=f"ConfObjId '{confObjId}' does not match with confInfo entity attribute '{confInfo.confId}'",
                status_code=400,
            )

        if confInfo.uri is not None:
            logger.warning("Could not change sip uri of a conference")
            raise HTTPException(
                detail="Could not change sip uri of a conference",
                status_code=400,
            )

        if confInfo.subject is not None and confInfo.subject.strip() == "":
            logger.warning("Could not remove title of a conference")
            raise HTTPException(
                detail="Could not remove title of a conference",
                status_code=400,
            )

        if confInfo.conferenceTime is not None or confInfo.duration is not None:
            if confInfo.conferenceTime is None or confInfo.duration is None:
                logger.warning(
                    "Could not update a conf element if only 'duration' or 'conferenceTime' is provided, required both or no one"
                )
                raise HTTPException(
                    detail="Could not update a conf element if only 'duration' or 'conferenceTime' is provided, required both or no one",
                    status_code=400,
                )

            if confInfo.duration < 0:
                logger.warning(
                    f"Conference could not have a negative duration: {confInfo.duration}"
                )
                raise HTTPException(
                    detail="Conference could not have a negative duration",
                    status_code=400,
                )
        if len(confInfo.users) > 0:
            participantsNumber = 0
            for user in confInfo.users:
                participantsNumber += 1 if user.isParticipant else 0

            if participantsNumber == 0:
                logger.warning("Could not update the conference user list with no user")
                raise HTTPException(
                    detail="Could not update the conference user list with no user",
                    status_code=400,
                )
            for user in confInfo.users:
                if fieldsUtils.isAutoGenerateUserID(user.id):
                    logger.warning("Could not update users with an unregistered user")
                    raise HTTPException(
                        detail="Could not update users with an unregistered user",
                        status_code=400,
                    )

        has_same_user = has_multiple_time_same_user(confInfo.users)
        if has_same_user is not None:
            logger.warning(
                "Could not update the conference because found user '%s' multiple time",
                has_same_user,
            )
            raise HTTPException(
                detail="Could not update the conference with multiple time same user",
                status_code=400,
            )
        # --- Process action
        return await coreManager.updateConference(confObjId, confUserId, confInfo)

    except Exception as e:
        logger.error("Error while updateConference: {0}".format(e))
        raise e


# ------------------------------
# --------- Conferences --------
# ------------------------------


def getConferenceList(
    filters: ConferenceListSearchFilters,
    confObjId: Union[str, None],
    confUserId: Union[str, None],
    coreManager: SDKCoreManager,
) -> list[ConferenceInfoSummary]:
    """
    Retrieve the summary of all conference in the conference manager that match the filters

    Parameters:
    - filters: Filters to use to search the conference
    - confObjId: (Optional) ID that refer to a conference - should be None
    - confUserId: (Optional) ID of the user that want to perform the action
    - coreManager: The coreManager with its Linphone Core that will be used to perform the action
    - config: configuration of the application

    Return: A list containing the summary of all conference

    Raise: HTTPException or Exception if action could not be performed successfully
    """
    logger.debug(f"Get all conference that match the filters {filters}")
    try:
        # --- Check fields
        if confObjId is not None:
            logger.warning(ERROR_CONFOBJID_NOT_NULL)
            raise HTTPException(
                detail=ERROR_CONFOBJID_NOT_NULL,
                status_code=400,
            )

        if confUserId is None:
            logger.warning(ERROR_CONFUSERID_NULL)
            raise HTTPException(
                detail=ERROR_CONFUSERID_NULL,
                status_code=400,
            )
        else:
            if fieldsUtils.isAutoGenerateXCONUserID(confUserId):
                logger.warning(ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE)
                raise HTTPException(
                    detail=ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE, status_code=400
                )
            if not fieldsUtils.checkXCONUserID(confUserId):
                logger.warning(ERROR_CONFUSERID_NOT_REGEXP)
                raise HTTPException(detail=ERROR_CONFUSERID_NOT_REGEXP, status_code=400)

        # --- Process action
        return coreManager.getConferenceList(confUserId, filters)

    except Exception as e:
        logger.error("Error while getConferenceList: {0}".format(e))
        raise e


# ------------------------------
# ------------ Users -----------
# ------------------------------


def getConferenceUsersList(
    confObjId: Union[str, None],
    confUserId: Union[str, None],
    coreManager: SDKCoreManager,
) -> list[UserInfo]:
    """
    Retrieve the users information that are all in a conference

    Parameters:
    - confObjId: (Optional) ID that refer to the conference
    - confUserId: (Optional) ID of the user that want to perform the action
    - coreManager: The coreManager with its Linphone Core that will be used to perform the action
    - config: configuration of the application

    Return: A list containing the information of the users

    Raise: HTTPException or Exception if action could not be performed successfully
    """
    logger.debug(
        f"Retrieve the conference user list with confObjId='{confObjId}'; confUserId='{confUserId}'"
    )
    try:
        # --- Check fields
        if confObjId is None:
            logger.warning(ERROR_CONFOBJID_NULL)
            raise HTTPException(
                detail=ERROR_CONFOBJID_NULL,
                status_code=400,
            )
        else:
            if fieldsUtils.isAutoGenerateXCONObjID(confObjId):
                logger.warning(ERROR_CONFOBJID_COULD_NOT_AUTOGENERATE)
                raise HTTPException(
                    detail=ERROR_CONFOBJID_COULD_NOT_AUTOGENERATE, status_code=400
                )
            if not fieldsUtils.checkXCONObjID(confObjId):
                logger.warning(ERROR_CONFOBJID_NOT_REGEXP)
                raise HTTPException(detail=ERROR_CONFOBJID_NOT_REGEXP, status_code=400)

        if confUserId is None:
            logger.warning(ERROR_CONFUSERID_NULL)
            raise HTTPException(
                detail=ERROR_CONFUSERID_NULL,
                status_code=400,
            )
        else:
            if fieldsUtils.isAutoGenerateXCONUserID(confUserId):
                logger.warning(ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE)
                raise HTTPException(
                    detail=ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE, status_code=400
                )
            if not fieldsUtils.checkXCONUserID(confUserId):
                logger.warning(ERROR_CONFUSERID_NOT_REGEXP)
                raise HTTPException(detail=ERROR_CONFUSERID_NOT_REGEXP, status_code=400)

        # --- Process action
        return coreManager.getConferenceUserList(confObjId, confUserId)

    except Exception as e:
        logger.error("Error while getConferenceUsersList: {0}".format(e))
        raise e


async def updateConferenceUsersList(
    usersList: list[UserInfo],
    confObjId: Union[str, None],
    confUserId: Union[str, None],
    coreManager: SDKCoreManager,
) -> None:
    """
    Update the users information that are in a conference

    Parameters:
    - usersList: A list of all participant information
    - confObjId: (Optional) ID that refer to the conference
    - confUserId: (Optional) ID of the user that want to perform the action
    - coreManager: The coreManager with its Linphone Core that will be used to perform the action
    - config: configuration of the application

    Raise: HTTPException or Exception if action could not be performed successfully
    """
    logger.debug(
        f"Update the conference user list with confObjId='{confObjId}'; confUserId='{confUserId}'; usersList={usersList}"
    )
    try:
        # --- Check fields
        if confObjId is None:
            logger.warning(ERROR_CONFOBJID_NULL)
            raise HTTPException(
                detail=ERROR_CONFOBJID_NULL,
                status_code=400,
            )
        else:
            if fieldsUtils.isAutoGenerateXCONObjID(confObjId):
                logger.warning(ERROR_CONFOBJID_COULD_NOT_AUTOGENERATE)
                raise HTTPException(
                    detail=ERROR_CONFOBJID_COULD_NOT_AUTOGENERATE, status_code=400
                )
            if not fieldsUtils.checkXCONObjID(confObjId):
                logger.warning(ERROR_CONFOBJID_NOT_REGEXP)
                raise HTTPException(detail=ERROR_CONFOBJID_NOT_REGEXP, status_code=400)

        if confUserId is None:
            logger.warning(ERROR_CONFUSERID_NULL)
            raise HTTPException(
                detail=ERROR_CONFUSERID_NULL,
                status_code=400,
            )
        else:
            if fieldsUtils.isAutoGenerateXCONUserID(confUserId):
                logger.warning(ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE)
                raise HTTPException(
                    detail=ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE, status_code=400
                )
            if not fieldsUtils.checkXCONUserID(confUserId):
                logger.warning(ERROR_CONFUSERID_NOT_REGEXP)
                raise HTTPException(detail=ERROR_CONFUSERID_NOT_REGEXP, status_code=400)

        participantsNumber = 0
        for user in usersList:
            participantsNumber += 1 if user.isParticipant else 0

        if participantsNumber == 0:
            logger.warning("Could not update the conference user list with no user")
            raise HTTPException(
                detail="Could not update the conference user list with no user",
                status_code=400,
            )
        for user in usersList:
            if fieldsUtils.isAutoGenerateUserID(user.id):
                logger.warning("Could not update users with an unregistered user")
                raise HTTPException(
                    detail="Could not update users with an unregistered user",
                    status_code=400,
                )

        has_same_user = has_multiple_time_same_user(usersList)
        if has_same_user is not None:
            logger.warning(
                "Could not update the conference user list because found user '%s' multiple time",
                has_same_user,
            )
            raise HTTPException(
                detail="Could not update the conference user list with multiple time same user",
                status_code=400,
            )

        # --- Process action
        await coreManager.updateConferenceUserList(confObjId, confUserId, usersList)

    except Exception as e:
        logger.error("Error while updateConferenceUsersList: {0}".format(e))
        raise e


# ------------------------------
# ------------ User ------------
# ------------------------------


async def createConferenceUser(
    userInfo: Union[UserInfo, None],
    confObjId: Union[str, None],
    confUserId: Union[str, None],
    coreManager: SDKCoreManager,
) -> None:
    """
    Add a user in an existing conference

    Parameters:
    - userInfo: The information about the user to add
    - confObjId: (Optional) ID that refer to the conference
    - confUserId: (Optional) ID of the user that want to perform the action
    - coreManager: The coreManager with its Linphone Core that will be used to perform the action
    - config: configuration of the application

    Raise: HTTPException or Exception if action could not be performed successfully
    """
    logger.debug(
        f"Create a conference user with confObjId='{confObjId}'; confUserId='{confUserId}'; userInfo={userInfo}"
    )
    try:
        # --- Check fields
        if confObjId is None:
            logger.warning(ERROR_CONFOBJID_NULL)
            raise HTTPException(
                detail=ERROR_CONFOBJID_NULL,
                status_code=400,
            )
        else:
            if fieldsUtils.isAutoGenerateXCONObjID(confObjId):
                logger.warning(ERROR_CONFOBJID_COULD_NOT_AUTOGENERATE)
                raise HTTPException(
                    detail=ERROR_CONFOBJID_COULD_NOT_AUTOGENERATE, status_code=400
                )
            if not fieldsUtils.checkXCONObjID(confObjId):
                logger.warning(ERROR_CONFOBJID_NOT_REGEXP)
                raise HTTPException(detail=ERROR_CONFOBJID_NOT_REGEXP, status_code=400)

        if confUserId is None:
            logger.warning("Could not create an unregistered user in a conference")
            raise HTTPException(
                detail="Could not create an unregistered user in a conference",
                status_code=400,
            )
        else:
            if fieldsUtils.isAutoGenerateXCONUserID(confUserId):
                logger.warning(ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE)
                raise HTTPException(
                    detail=ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE,
                    status_code=400,
                )
            if not fieldsUtils.checkXCONUserID(confUserId):
                logger.warning(ERROR_CONFUSERID_NOT_REGEXP)
                raise HTTPException(detail=ERROR_CONFUSERID_NOT_REGEXP, status_code=400)

        if userInfo is not None:
            if fieldsUtils.isAutoGenerateXCONUserID(userInfo.id):
                logger.warning(
                    "Could not create an unregistered third user in a conference"
                )
                raise HTTPException(
                    detail="Could not create an unregistered third user in a conference",
                    status_code=400,
                )
            if not fieldsUtils.checkXCONUserID(userInfo.id):
                logger.warning(ERROR_USERINFO_URI_NOT_REGEXP)
                raise HTTPException(
                    detail=ERROR_USERINFO_URI_NOT_REGEXP, status_code=400
                )
            if userInfo.id == confUserId:
                logger.warning("Could not add himself in a conference")
                raise HTTPException(
                    detail="Could not add himself in a conference",
                    status_code=400,
                )
        else:
            logger.warning("Could not add himself in a conference")
            raise HTTPException(
                detail="Could not add himself in a conference",
                status_code=400,
            )

        return await coreManager.createConferenceUser(confObjId, confUserId, userInfo)

    except Exception as e:
        logger.error("Error while createConferenceUser: {0}".format(e))
        raise e


def getConferenceUser(
    userInfo: Union[UserInfo, None],
    confObjId: Union[str, None],
    confUserId: Union[str, None],
    coreManager: SDKCoreManager,
) -> UserInfo:
    """
    Retrieve the user information that is in an existing conference

    Parameters:
    - userInfo: (Optional) The information about the user to search - use the userId - None if you want to search yourself
    - confObjId: (Optional) ID that refer to the conference
    - confUserId: (Optional) ID of the user that want to perform the action
    - coreManager: The coreManager with its Linphone Core that will be used to perform the action
    - config: configuration of the application

    Return: The information about the founded user in the conference

    Raise: HTTPException or Exception if action could not be performed successfully
    """
    logger.debug(
        f"Retrieve a conference user with confObjId='{confObjId}'; confUserId='{confUserId}'; userInfo={userInfo}"
    )
    try:
        # --- Check fields
        if confObjId is None:
            logger.warning(ERROR_CONFOBJID_NULL)
            raise HTTPException(
                detail=ERROR_CONFOBJID_NULL,
                status_code=400,
            )
        else:
            if fieldsUtils.isAutoGenerateXCONObjID(confObjId):
                logger.warning(ERROR_CONFOBJID_COULD_NOT_AUTOGENERATE)
                raise HTTPException(
                    detail=ERROR_CONFOBJID_COULD_NOT_AUTOGENERATE, status_code=400
                )
            if not fieldsUtils.checkXCONObjID(confObjId):
                logger.warning(ERROR_CONFOBJID_NOT_REGEXP)
                raise HTTPException(detail=ERROR_CONFOBJID_NOT_REGEXP, status_code=400)

        if confUserId is None:
            logger.warning(ERROR_CONFUSERID_NULL)
            raise HTTPException(
                detail=ERROR_CONFUSERID_NULL,
                status_code=400,
            )
        else:
            if fieldsUtils.isAutoGenerateXCONUserID(confUserId):
                logger.warning(ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE)
                raise HTTPException(
                    detail=ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE, status_code=400
                )
            if not fieldsUtils.checkXCONUserID(confUserId):
                logger.warning(ERROR_CONFUSERID_NOT_REGEXP)
                raise HTTPException(detail=ERROR_CONFUSERID_NOT_REGEXP, status_code=400)
        if userInfo is not None:
            if fieldsUtils.isAutoGenerateXCONUserID(userInfo.id):
                logger.warning(ERROR_USERINFO_URI_COULD_NOT_AUTOGENERATE)
                raise HTTPException(
                    detail=ERROR_USERINFO_URI_COULD_NOT_AUTOGENERATE, status_code=400
                )
            if not fieldsUtils.checkXCONUserID(userInfo.id):
                logger.warning(ERROR_USERINFO_URI_NOT_REGEXP)
                raise HTTPException(
                    detail=ERROR_USERINFO_URI_NOT_REGEXP, status_code=400
                )
            if userInfo.id == confUserId:
                logger.warning(
                    "Could no have a userInfo with the same xcon-userid as confUserID"
                )
                raise HTTPException(
                    detail="Could no have a userInfo with the same xcon-userid as confUserID",
                    status_code=400,
                )

        # --- Process action
        if userInfo is None:
            return coreManager.getConferenceUser(confObjId, confUserId, confUserId)
        else:
            return coreManager.getConferenceUser(confObjId, confUserId, userInfo.id)

    except Exception as e:
        logger.error("Error while getConferenceUser{0}".format(e))
        raise e


async def updateConferenceUser(
    userInfo: UserInfo,
    confObjId: Union[str, None],
    confUserId: Union[str, None],
    coreManager: SDKCoreManager,
) -> None:
    """
    Update the user information that is in an existing conference

    Parameters:
    - userInfo: The information about the user to update
    - confObjId: (Optional) ID that refer to the conference
    - confUserId: (Optional) ID of the user that want to perform the action
    - coreManager: The coreManager with its Linphone Core that will be used to perform the action
    - config: configuration of the application

    Raise: HTTPException or Exception if action could not be performed successfully
    """
    logger.debug(
        f"Update a conference user with confObjId='{confObjId}'; confUserId='{confUserId}'; userInfo={userInfo}"
    )
    try:
        # --- Check fields
        if confObjId is None:
            logger.warning(ERROR_CONFOBJID_NULL)
            raise HTTPException(
                detail=ERROR_CONFOBJID_NULL,
                status_code=400,
            )
        else:
            if fieldsUtils.isAutoGenerateXCONObjID(confObjId):
                logger.warning(ERROR_CONFOBJID_COULD_NOT_AUTOGENERATE)
                raise HTTPException(
                    detail=ERROR_CONFOBJID_COULD_NOT_AUTOGENERATE, status_code=400
                )
            if not fieldsUtils.checkXCONObjID(confObjId):
                logger.warning(ERROR_CONFOBJID_NOT_REGEXP)
                raise HTTPException(detail=ERROR_CONFOBJID_NOT_REGEXP, status_code=400)

        if confUserId is None:
            logger.warning(ERROR_CONFUSERID_NULL)
            raise HTTPException(
                detail=ERROR_CONFUSERID_NULL,
                status_code=400,
            )
        else:
            if fieldsUtils.isAutoGenerateXCONUserID(confUserId):
                logger.warning(ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE)
                raise HTTPException(
                    detail=ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE, status_code=400
                )
            if not fieldsUtils.checkXCONUserID(confUserId):
                logger.warning(ERROR_CONFUSERID_NOT_REGEXP)
                raise HTTPException(detail=ERROR_CONFUSERID_NOT_REGEXP, status_code=400)

        if fieldsUtils.isAutoGenerateXCONUserID(userInfo.id):
            logger.warning(ERROR_USERINFO_URI_COULD_NOT_AUTOGENERATE)
            raise HTTPException(
                detail=ERROR_USERINFO_URI_COULD_NOT_AUTOGENERATE, status_code=400
            )
        if not fieldsUtils.checkXCONUserID(userInfo.id):
            logger.warning(ERROR_USERINFO_URI_NOT_REGEXP)
            raise HTTPException(detail=ERROR_USERINFO_URI_NOT_REGEXP, status_code=400)

        # --- Process action
        await coreManager.updateConferenceUser(confObjId, confUserId, userInfo)

    except Exception as e:
        logger.error("Error while updateConferenceUser: {0}".format(e))
        raise e


async def deleteConferenceUser(
    userInfo: Union[UserInfo, None],
    confObjId: Union[str, None],
    confUserId: Union[str, None],
    coreManager: SDKCoreManager,
) -> None:
    """
    Delete an user from an existing conference

    Parameters:
    - userInfo: (Optional) The information about the user to delete - use the userId - None if you want to delete yourself
    - confObjId: (Optional) ID that refer to the conference
    - confUserId: (Optional) ID of the user that want to perform the action
    - coreManager: The coreManager with its Linphone Core that will be used to perform the action
    - config: configuration of the application

    Raise: HTTPException or Exception if action could not be performed successfully
    """
    logger.debug(
        f"Delete a conference user with confObjId='{confObjId}'; confUserId='{confUserId}'; userInfo={userInfo}"
    )
    try:
        # --- Check fields
        if confObjId is None:
            logger.warning(ERROR_CONFOBJID_NULL)
            raise HTTPException(
                detail=ERROR_CONFOBJID_NULL,
                status_code=400,
            )
        else:
            if fieldsUtils.isAutoGenerateXCONObjID(confObjId):
                logger.warning(ERROR_CONFOBJID_COULD_NOT_AUTOGENERATE)
                raise HTTPException(
                    detail=ERROR_CONFOBJID_COULD_NOT_AUTOGENERATE, status_code=400
                )
            if not fieldsUtils.checkXCONObjID(confObjId):
                logger.warning(ERROR_CONFOBJID_NOT_REGEXP)
                raise HTTPException(detail=ERROR_CONFOBJID_NOT_REGEXP, status_code=400)

        if confUserId is None:
            logger.warning(ERROR_CONFUSERID_NULL)
            raise HTTPException(
                detail=ERROR_CONFUSERID_NULL,
                status_code=400,
            )
        else:
            if fieldsUtils.isAutoGenerateXCONUserID(confUserId):
                logger.warning(ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE)
                raise HTTPException(
                    detail=ERROR_CONFUSERID_COULD_NOT_AUTOGENERATE, status_code=400
                )
            if not fieldsUtils.checkXCONUserID(confUserId):
                logger.warning(ERROR_CONFUSERID_NOT_REGEXP)
                raise HTTPException(detail=ERROR_CONFUSERID_NOT_REGEXP, status_code=400)

        if userInfo is not None:
            if fieldsUtils.isAutoGenerateXCONUserID(userInfo.id):
                logger.warning(ERROR_USERINFO_URI_COULD_NOT_AUTOGENERATE)
                raise HTTPException(
                    detail=ERROR_USERINFO_URI_COULD_NOT_AUTOGENERATE, status_code=400
                )
            if not fieldsUtils.checkXCONUserID(userInfo.id):
                logger.warning(ERROR_USERINFO_URI_NOT_REGEXP)
                raise HTTPException(
                    detail=ERROR_USERINFO_URI_NOT_REGEXP, status_code=400
                )
            if confUserId == userInfo.id:
                logger.warning(
                    "UserRequest could no have a userInfo with the same xcon-userid as confUserID"
                )
                raise HTTPException(
                    detail="UserRequest could no have a userInfo with the same xcon-userid as confUserID",
                    status_code=400,
                )

        # --- Process action
        if userInfo is None:
            logger.warning("Could not delete himself from a conference")
            raise HTTPException(
                detail="Could not delete himself from a conference", status_code=400
            )
        else:
            return await coreManager.deleteConferenceUser(
                confObjId, confUserId, userInfo.id
            )

    except Exception as e:
        logger.error("Error while deleteConferenceUser: {0}".format(e))
        raise e


# ------------------------------
# ----------- Utils ------------
# ------------------------------


def has_multiple_time_same_user(user_list: list[UserInfo]) -> Union[str, None]:
    """
    Check if an user_list has multiple tiem the same user

    :param user_list: The list of user
    :type user_list: list[UserInfo]
    :return: The userID if an user exist multiple time, None otherwise
    :rtype: Union[str, None]
    """
    if len(user_list) == 0:
        return None
    userID_counts = Counter([user.id for user in user_list])
    most_common_userID = userID_counts.most_common(1)[0]
    return most_common_userID[0] if most_common_userID[1] > 1 else None
