# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Annotated, Callable, Union
from fastapi import APIRouter, Body, Depends, HTTPException, Header, Path, Request
from fastapi_utils.cbv import cbv
from urllib import parse

from pydantic import BaseModel
from flexisipccmp.Utils.ConfigUtils import config
from flexisipccmp.Conference.Conference import (
    ConferenceInfo,
    ConferenceInfoSummary,
    ConferenceListSearchFilters,
    ParticipantRole,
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
from flexisipccmp.ConferenceManager.ConferenceManager import getConference
from flexisipccmp.LinphoneSDKManager.LinphoneSDKManager import SDKManager
import logging

logger = logging.getLogger(__name__)


router = APIRouter()


class ConferenceInfoCreateRequest(BaseModel):
    subject: str
    description: Union[str, None] = None
    conferenceTime: int
    duration: int
    users: list[UserInfo]

    def toConferenceInfo(self) -> ConferenceInfo:
        organizers: list[UserInfo] = list(filter(lambda x: x.isOrganizer, self.users))
        organizer = organizers[0].id if len(organizers) == 1 else None
        return ConferenceInfo(
            **self.dict(),
            confId=f"xcon:AUTO_GENERATE_01@{config.conferenceServer.conference_focus_server_domain}",
            icsUID=f"{self.conferenceTime}Z@{config.conferenceServer.conference_focus_server_domain}",
            organizer=organizer,
        )


class ConferenceInfoUpdateRequest(BaseModel):
    subject: Union[str, None] = None
    description: Union[str, None] = None
    conferenceTime: Union[int, None] = None
    duration: Union[int, None] = None
    users: list[UserInfo]

    def toConferenceInfo(self, confId: str) -> ConferenceInfo:
        organizers: list[UserInfo] = list(filter(lambda x: x.isOrganizer, self.users))
        organizer = organizers[0].id if len(organizers) == 1 else None
        return ConferenceInfo(
            **self.dict(),
            confId=confId,
            icsUID=f"{self.conferenceTime}Z@{config.conferenceServer.conference_focus_server_domain}"
            if self.conferenceTime or self.duration
            else None,
            organizer=organizer,
        )


class ConferenceInfoResponse(BaseModel):
    subject: str
    confId: str
    uri: str
    description: Union[str, None] = None
    conferenceTime: int
    duration: int
    users: list[UserInfo]


@cbv(router)
class JSONRouter:
    """
    A class to create an router for FastAPI. This router respond to JSON request.
    It need a SDKManager to contact the linphone sdk when a request is received
    """

    def __init__(
        self,
        sdkManager: SDKManager,
        auth_dependency: Callable[[], Union[tuple[str], None]],
    ):
        logger.debug("Create a new JSON Router")
        self._sdkManager = sdkManager

        # ----------------------
        # ----- Conference -----
        # ----------------------

        # Create a conference
        @router.put(
            "/conf",
            tags=["Conference"],
            openapi_extra={
                "requestBody": {
                    "content": {
                        "application/json": {
                            "example": {
                                "confObjID": None,
                                "confInfo": {
                                    "subject": "My Conference",
                                    "description": "A more detailed description about the daily",
                                    "conferenceTime": 1995876000,
                                    "duration": 390,
                                    "users": [
                                        {
                                            "id": "xcon-userid:test_ccmp_alice@sip.linphone.org",
                                            "role": "2",
                                            "isParticipant": True,
                                            "isOrganizer": False,
                                        },
                                        {
                                            "id": "xcon-userid:test_ccmp_bob@sip.linphone.org",
                                            "role": "2",
                                            "isParticipant": True,
                                            "isOrganizer": False,
                                        },
                                        {
                                            "id": "xcon-userid:ajorgensen_test_01@sip.linphone.org",
                                            "role": "2",
                                            "isParticipant": True,
                                            "isOrganizer": True,
                                        },
                                    ],
                                },
                            }
                        }
                    }
                }
            },
        )
        async def create_new_conference(
            request: Request,
            user_auth_info: Annotated[
                Union[tuple[str], None],
                Depends(auth_dependency),
            ],
            confUserID: Annotated[str, Header()],
            confInfo: Annotated[ConferenceInfoCreateRequest, Body()],
            confObjID: Annotated[Union[str, None], Body()] = None,
        ) -> ConferenceInfoResponse:
            logger.info(
                f"JSON create conference request from '{request.client}' to '{request.url}'"
            )
            try:
                # Get fields
                confObjID = parse.unquote(confObjID) if confObjID else None
                confUserID = parse.unquote(confUserID)
                logger.debug(
                    f"Parameters of request : confObjID='{confObjID}', confUserID='{confUserID}', confInfo={confInfo}"
                )
                # Create the conference
                coreManager = self._sdkManager.getCoreManager("coreManager")
                returnConfInfo = ConferenceInfoResponse(
                    **(
                        await createConference(
                            confInfo.toConferenceInfo(),
                            confObjID,
                            confUserID,
                            coreManager,
                        )
                    ).dict()
                )
                logger.info(
                    f"Respond with a 200 status. JSON Response: {returnConfInfo}"
                )
                return returnConfInfo
            except HTTPException as e:
                raise e
            except Exception as e:
                logger.error(e)
                raise HTTPException(detail=e.__str__(), status_code=500) from e

        # Get a conference
        @router.get(
            "/conf/{confObjID}",
            tags=["Conference"],
        )
        def get_conference_information(
            request: Request,
            user_auth_info: Annotated[
                Union[tuple[str], None],
                Depends(auth_dependency),
            ],
            confObjID: Annotated[
                str,
                Path(
                    openapi_examples={
                        "default": {
                            "value": "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
                        }
                    }
                ),
            ],
            confUserID: Annotated[str, Header()],
        ) -> ConferenceInfoResponse:
            logger.info(
                f"JSON retrieve conference request from '{request.client}' to '{request.url}'"
            )
            try:
                # Get fields
                confObjID = parse.unquote(confObjID)
                confUserID = parse.unquote(confUserID)
                logger.debug(
                    f"Parameters of request : confObjID='{confObjID}', confUserID='{confUserID}'"
                )
                # Get the conference
                coreManager = self._sdkManager.getCoreManager("coreManager")
                returnConfInfo = ConferenceInfoResponse(
                    **getConference(confObjID, confUserID, coreManager).dict()
                )
                logger.info(
                    f"Respond with a 200 status. JSON Response: {returnConfInfo}"
                )
                return returnConfInfo
            except HTTPException as e:
                raise e
            except Exception as e:
                logger.error(e)
                raise HTTPException(detail=e.__str__(), status_code=500) from e

        # Update a conference
        @router.patch(
            "/conf/{confObjID}",
            tags=["Conference"],
        )
        async def update_conference_information(
            request: Request,
            user_auth_info: Annotated[
                Union[tuple[str], None],
                Depends(auth_dependency),
            ],
            confObjID: Annotated[
                str,
                Path(
                    openapi_examples={
                        "default": {
                            "value": "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
                        }
                    }
                ),
            ],
            confUserID: Annotated[str, Header()],
            confInfo: Annotated[
                Union[ConferenceInfoUpdateRequest, None],
                Body(
                    examples=[
                        {
                            "subject": "Again change the title",
                            "description": "Again change the description",
                            "conferenceTime": 16740925200,
                            "duration": 45,
                            "users": [
                                {
                                    "id": "xcon-userid:test_ccmp_bob@sip.linphone.org",
                                    "role": "2",
                                    "isParticipant": True,
                                    "isOrganizer": False,
                                },
                                {
                                    "id": "xcon-userid:test_ccmp_charles@sip.linphone.org",
                                    "role": "2",
                                    "isParticipant": True,
                                    "isOrganizer": False,
                                },
                                {
                                    "id": "xcon-userid:ajorgensen_test_01@sip.linphone.org",
                                    "role": "2",
                                    "isParticipant": False,
                                    "isOrganizer": True,
                                },
                            ],
                        }
                    ]
                ),
            ] = None,
        ) -> ConferenceInfoResponse:
            logger.info(
                f"JSON update conference request from '{request.client}' to '{request.url}'"
            )
            try:
                # Get fields
                confObjID = parse.unquote(confObjID)
                confUserID = parse.unquote(confUserID)
                logger.debug(
                    f"Parameters of request : confObjID='{confObjID}', confUserID='{confUserID}', confInfo={confInfo}"
                )
                # Update the conference
                coreManager = self._sdkManager.getCoreManager("coreManager")
                returnConfInfo = ConferenceInfoResponse(
                    **(
                        await updateConference(
                            confInfo.toConferenceInfo(confObjID),
                            confObjID,
                            confUserID,
                            coreManager,
                        )
                    ).dict()
                )
                logger.info(
                    f"Respond with a 200 status. JSON Response: {returnConfInfo}"
                )
                return returnConfInfo
            except HTTPException as e:
                raise e
            except Exception as e:
                logger.error(e)
                raise HTTPException(detail=e.__str__(), status_code=500) from e

        # Delete a conference
        @router.delete(
            "/conf/{confObjID}",
            tags=["Conference"],
        )
        async def delete_conference(
            request: Request,
            user_auth_info: Annotated[
                Union[tuple[str], None],
                Depends(auth_dependency),
            ],
            confObjID: Annotated[
                str,
                Path(
                    openapi_examples={
                        "default": {
                            "value": "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
                        }
                    }
                ),
            ],
            confUserID: Annotated[str, Header()],
        ) -> None:
            logger.info(
                f"JSON delete conference request from '{request.client}' to '{request.url}'"
            )
            try:
                # Get fields
                confObjID = parse.unquote(confObjID)
                confUserID = parse.unquote(confUserID)
                logger.debug(
                    f"Parameters of request : confObjID='{confObjID}', confUserID='{confUserID}'"
                )
                # Delete the conference
                coreManager = self._sdkManager.getCoreManager("coreManager")
                await deleteConference(confObjID, confUserID, coreManager)
                logger.info("Respond with a 200 status.")
            except HTTPException as e:
                raise e
            except Exception as e:
                logger.error(e)
                raise HTTPException(detail=e.__str__(), status_code=500) from e

        # ----------------------
        # ----- Conferences ----
        # ----------------------

        # Get a list of conferences
        @router.get(
            "/confs",
            tags=["Conference List"],
        )
        def get_conference_list(
            request: Request,
            user_auth_info: Annotated[
                Union[tuple[str], None],
                Depends(auth_dependency),
            ],
            confUserID: Annotated[str, Header()],
        ) -> list[ConferenceInfoSummary]:
            logger.info(
                f"JSON retrieve list of conference request from '{request.client}' to '{request.url}'"
            )
            try:
                # Get fields
                confUserID = parse.unquote(confUserID)
                logger.debug(f"Parameters of request : confUserID='{confUserID}'")
                filters = ConferenceListSearchFilters(
                    searchTitle=None, searchUserId=None
                )
                # Get the conference list
                coreManager = self._sdkManager.getCoreManager("coreManager")
                returnConfsInfo = getConferenceList(
                    filters, None, confUserID, coreManager
                )
                logger.info(
                    f"Respond with a 200 status. JSON Response: {returnConfsInfo}"
                )
                return returnConfsInfo
            except HTTPException as e:
                raise e
            except Exception as e:
                logger.error(e)
                raise HTTPException(detail=e.__str__(), status_code=500) from e

        # ----------------------
        # -------- User --------
        # ----------------------

        # Create a new user in a conference
        @router.put(
            "/conf/{confObjID}/user",
            tags=["Conference User"],
        )
        async def add_user_in_conference(
            request: Request,
            user_auth_info: Annotated[
                Union[tuple[str], None],
                Depends(auth_dependency),
            ],
            confObjID: Annotated[
                str,
                Path(
                    openapi_examples={
                        "default": {
                            "value": "xcon:pr_fUhLtYFqooaVy4..6xl0eZDIJV52XZR4c0mUvOh8sYWjb3d9mYook7Dohdl5G@sip.linphone.org"
                        }
                    }
                ),
            ],
            confUserID: Annotated[str, Header()],
            userInfo: Annotated[
                Union[UserInfo, None],
                Body(
                    examples=[
                        {
                            "id": "xcon-userid:test_ccmp_02@sip.linphone.org",
                            "role": "2",
                            "isParticipant": True,
                            "isOrganizer": False,
                        }
                    ]
                ),
            ] = None,
        ):
            logger.info(
                f"JSON create user request from '{request.client}' to '{request.url}'"
            )
            try:
                # Get fields
                confObjID = parse.unquote(confObjID)
                confUserID = parse.unquote(confUserID)
                logger.debug(
                    f"Parameters of request : confObjID='{confObjID}', confUserID='{confUserID}', userInfo={userInfo}"
                )
                # Create the conference user
                coreManager = self._sdkManager.getCoreManager("coreManager")
                await createConferenceUser(userInfo, confObjID, confUserID, coreManager)
                logger.info("Respond with a 200 status.")
            except HTTPException as e:
                raise e
            except Exception as e:
                logger.error(e)
                raise HTTPException(detail=e.__str__(), status_code=500) from e

        # Retrieve a user in a conference
        @router.get(
            "/conf/{confObjID}/user/{getUserID}",
            tags=["Conference User"],
        )
        def get_conference_user(
            request: Request,
            user_auth_info: Annotated[
                Union[tuple[str], None],
                Depends(auth_dependency),
            ],
            getUserID: Annotated[
                str,
                Path(
                    openapi_examples={
                        "default": {
                            "value": "xcon-userid:test_ccmp_alice@sip.linphone.org"
                        }
                    }
                ),
            ],
            confObjID: Annotated[
                Union[str, None],
                Path(
                    openapi_examples={
                        "default": {
                            "value": "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
                        }
                    }
                ),
            ],
            confUserID: Annotated[str, Header()],
        ):
            logger.info(
                f"JSON retrieve user request from '{request.client}' to '{request.url}'"
            )
            try:
                # Get fields
                confObjID = parse.unquote(confObjID) if confObjID else None
                confUserID = parse.unquote(confUserID)
                logger.debug(
                    f"Parameters of request : confObjID='{confObjID}', confUserID='{confUserID}', getUserID={getUserID}"
                )
                # Retrieve the conference user
                coreManager = self._sdkManager.getCoreManager("coreManager")
                returnUserInfo = getConferenceUser(
                    (
                        UserInfo(
                            id=getUserID,
                            sipURI=None,
                            role=ParticipantRole.ParticipantRoleUnknown,
                            isOrganizer=False,
                            isParticipant=True,
                        )
                        if getUserID != confUserID
                        else None
                    ),
                    confObjID,
                    confUserID,
                    coreManager,
                )
                logger.info(
                    f"Respond with a 200 status. JSON Response: {returnUserInfo}"
                )
                return returnUserInfo
            except HTTPException as e:
                raise e
            except Exception as e:
                logger.error(e)
                raise HTTPException(detail=e.__str__(), status_code=500) from e

        # Update a user in a conference
        @router.patch(
            "/conf/{confObjID}/user",
            tags=["Conference User"],
        )
        async def update_conference_user(
            request: Request,
            user_auth_info: Annotated[
                Union[tuple[str], None],
                Depends(auth_dependency),
            ],
            userInfo: Annotated[
                UserInfo,
                Body(
                    examples=[
                        {
                            "id": "xcon-userid:test_ccmp_alice@sip.linphone.org",
                            "role": "2",
                            "isParticipant": True,
                            "isOrganizer": False,
                        }
                    ]
                ),
            ],
            confObjID: Annotated[
                Union[str, None],
                Path(
                    openapi_examples={
                        "default": {
                            "value": "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
                        }
                    }
                ),
            ],
            confUserID: Annotated[str, Header()],
        ):
            logger.info(
                f"JSON update user request from '{request.client}' to '{request.url}'"
            )
            try:
                # Get fields
                confObjID = parse.unquote(confObjID) if confObjID else None
                confUserID = parse.unquote(confUserID)
                logger.debug(
                    f"Parameters of request : confObjID='{confObjID}', confUserID='{confUserID}', userInfo={userInfo}"
                )
                # Update the conference user
                coreManager = self._sdkManager.getCoreManager("coreManager")
                await updateConferenceUser(userInfo, confObjID, confUserID, coreManager)
                logger.info("Respond with a 200 status.")
            except HTTPException as e:
                raise e
            except Exception as e:
                logger.error(e)
                raise HTTPException(detail=e.__str__(), status_code=500) from e

        # Delete a user in a conference
        @router.delete(
            "/conf/{confObjID}/user/{deleteUserID}",
            tags=["Conference User"],
        )
        async def remove_user_from_conference(
            request: Request,
            user_auth_info: Annotated[
                Union[tuple[str], None],
                Depends(auth_dependency),
            ],
            confObjID: Annotated[
                str,
                Path(
                    openapi_examples={
                        "default": {
                            "value": "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
                        }
                    }
                ),
            ],
            confUserID: Annotated[str, Header()],
            deleteUserID: Annotated[
                str,
                Path(
                    openapi_examples={
                        "default": {
                            "value": "xcon-userid:ajorgensen_test_01@sip.linphone.org"
                        }
                    }
                ),
            ],
        ):
            logger.info(
                f"JSON delete user request from '{request.client}' to '{request.url}'"
            )
            try:
                # Get fields
                confObjID = parse.unquote(confObjID)
                confUserID = parse.unquote(confUserID)
                logger.debug(
                    f"Parameters of request : confObjID='{confObjID}', confUserID='{confUserID}', deleteUserID='{deleteUserID}'"
                )
                # Delete the conference user
                coreManager = self._sdkManager.getCoreManager("coreManager")
                await deleteConferenceUser(
                    UserInfo(
                        id=deleteUserID,
                        sipURI=None,
                        role=ParticipantRole.ParticipantRoleUnknown,
                        isOrganizer=False,
                        isParticipant=False,
                    ),
                    confObjID,
                    confUserID,
                    coreManager,
                )
                logger.info("Respond with a 200 status.")
            except HTTPException as e:
                raise e
            except Exception as e:
                logger.error(e)
                raise HTTPException(detail=e.__str__(), status_code=500) from e

        # ----------------------
        # -------- Users -------
        # ----------------------

        @router.get(
            "/conf/{confObjID}/users",
            tags=["Conference User List"],
        )
        def get_conference_user_list(
            request: Request,
            user_auth_info: Annotated[
                Union[tuple[str], None],
                Depends(auth_dependency),
            ],
            confUserID: Annotated[str, Header()],
            confObjID: Annotated[
                Union[str, None],
                Path(
                    openapi_examples={
                        "default": {
                            "value": "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
                        }
                    }
                ),
            ],
        ):
            logger.info(
                f"JSON retrieve users list request from '{request.client}' to '{request.url}'"
            )
            try:
                # Get fields
                confObjID = parse.unquote(confObjID) if confObjID else None
                confUserID = parse.unquote(confUserID)
                logger.debug(
                    f"Parameters of request : confObjID='{confObjID}', confUserID='{confUserID}'"
                )
                # Retrieve the conference users list
                coreManager = self._sdkManager.getCoreManager("coreManager")
                returnUsersInfoList = getConferenceUsersList(
                    confObjID, confUserID, coreManager
                )
                logger.info(
                    f"Respond with a 200 status. JSON Response: {returnUsersInfoList}"
                )
                return returnUsersInfoList
            except HTTPException as e:
                raise e
            except Exception as e:
                logger.error(e)
                raise HTTPException(detail=e.__str__(), status_code=500) from e

        @router.patch(
            "/conf/{confObjID}/users",
            tags=["Conference User List"],
        )
        async def update_conference_user_list(
            request: Request,
            user_auth_info: Annotated[
                Union[tuple[str], None],
                Depends(auth_dependency),
            ],
            users: Annotated[
                list[UserInfo],
                Body(
                    examples=[
                        [
                            {
                                "id": "xcon-userid:test_ccmp_bob@sip.linphone.org",
                                "role": "2",
                                "isParticipant": True,
                                "isOrganizer": False,
                            },
                            {
                                "id": "xcon-userid:test_ccmp_charles@sip.linphone.org",
                                "role": "2",
                                "isParticipant": True,
                                "isOrganizer": False,
                            },
                            {
                                "id": "xcon-userid:ajorgensen_test_01@sip.linphone.org",
                                "role": "2",
                                "isParticipant": False,
                                "isOrganizer": True,
                            },
                        ]
                    ]
                ),
            ],
            confObjID: Annotated[
                Union[str, None],
                Path(
                    openapi_examples={
                        "default": {
                            "value": "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
                        }
                    }
                ),
            ],
            confUserID: Annotated[
                str,
                Header(
                    examples=[
                        "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
                    ]
                ),
            ],
        ):
            logger.info(
                f"JSON retrieve users list request from '{request.client}' to '{request.url}'"
            )
            try:
                # Get fields
                confObjID = parse.unquote(confObjID) if confObjID else None
                confUserID = parse.unquote(confUserID)
                logger.debug(
                    f"Parameters of request : confObjID='{confObjID}', confUserID='{confUserID}, users='{users}''"
                )
                # Update the conference users list
                coreManager = self._sdkManager.getCoreManager("coreManager")
                await updateConferenceUsersList(
                    users, confObjID, confUserID, coreManager
                )
                logger.info("Respond with a 200 status.")
            except HTTPException as e:
                raise e
            except Exception as e:
                logger.error(e)
                raise HTTPException(detail=e.__str__(), status_code=500) from e
