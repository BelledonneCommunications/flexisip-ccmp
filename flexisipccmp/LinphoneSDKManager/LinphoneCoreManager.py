# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import asyncio
from fastapi import HTTPException, status
import linphone
from typing import Any, Tuple, Union
from flexisipccmp.LinphoneSDKManager.LinphoneConferenceSchedulerManager import (
    LinphoneConferenceSchedulerManager,
)
from flexisipccmp.Utils.ConfigUtils import config
from flexisipccmp.Utils.FieldsUtils import fieldsUtils
from flexisipccmp.Conference.Conference import (
    ConferenceInfo,
    ConferenceInfoSummary,
    ConferenceListSearchFilters,
    ParticipantRole,
    UserInfo,
    linphoneParticipantRoleToParticipantRole,
)

import logging

logger = logging.getLogger(__name__)


class SDKCoreManager:
    """
    Class that contain a core and do operation on it.
    """

    CORE_ITERATE_FREQUENCY = 0.02  # seconds
    BAD_RIGHTS_ERROR_MESSAGE = "You are not allowed to perform this action"
    MINIMUM_PARTICIPANT_ERROR_MESSAGE = (
        "Conference should have at least one participant"
    )

    def on_message_written(
        self,
        log_service: linphone.LoggingService,
        domain: str,
        level: linphone.LogLevel,
        message: str,
    ):
        if level == linphone.LogLevel.LogLevelTrace:
            logger.debug(message)
        elif level == linphone.LogLevel.LogLevelDebug:
            logger.debug(message)
        elif level == linphone.LogLevel.LogLevelMessage:
            logger.info(message)
        elif level == linphone.LogLevel.LogLevelWarning:
            logger.warning(message)
        elif level == linphone.LogLevel.LogLevelError:
            logger.error(message)
        elif level == linphone.LogLevel.LogLevelFatal:
            logger.fatal(message)

    coreIsOK = False
    _started: bool = False

    def __del__(self):
        logger.debug("Destroy Core Manager")
        self.stop()

    def __init__(self, factory: Any, factory_config):
        """
        Create a new Core Manager

        Parameters:
        - factory : A linphone factory element
        - factory_config : the config obtained form the factory
        """

        logger.debug("Create a new linphone Core Manager")
        self._factory = factory

        # Enable Core's logging service, will be used to add logs to SDK log file
        # self.setCoreLogging(config)
        self._logging_service = linphone.LoggingService.get()

        # Create and configure the core
        self._core = self._factory.create_core_with_config(factory_config, None)
        self._core.video_capture_enabled = False
        self._core.video_display_enabled = False
        self._core.max_calls = 0
        self._core.echo_cancellation_enabled = False
        self._core.conference_server_enabled = True

        # Add a listener on Core object
        self._core_listener = self._factory.create_core_listener()
        self._core_listener.on_global_state_changed = self.on_global_state_changed
        self._core.add_listener(self._core_listener)

    def setCoreLogging(self) -> None:
        logger.debug("Set the logging service for Core")
        if config.flexisipCCMP.sdk_log_level == logging.CRITICAL:
            logLevel = linphone.LogLevel.LogLevelFatal
        elif config.flexisipCCMP.sdk_log_level == logging.ERROR:
            logLevel = linphone.LogLevel.LogLevelError
        elif config.flexisipCCMP.sdk_log_level == logging.WARNING:
            logLevel = linphone.LogLevel.LogLevelWarning
        elif config.flexisipCCMP.sdk_log_level == logging.INFO:
            logLevel = linphone.LogLevel.LogLevelMessage
        elif config.flexisipCCMP.sdk_log_level == logging.DEBUG:
            logLevel = linphone.LogLevel.LogLevelDebug
        elif config.flexisipCCMP.sdk_log_level == logging.NOTSET:
            logLevel = linphone.LogLevel.LogLevelTrace
        else:
            logLevel = linphone.LogLevel.LogLevelTrace

        # Enable Core's logging service, will be used to add logs to SDK log file
        self._logging_service = linphone.LoggingService.get()
        self._logging_service.set_log_level(logLevel)

        self._logging_service.domain = "flexisipCCMP"
        listener = self._factory.create_logging_service_listener()
        listener.on_log_message_written = self.on_message_written
        self._logging_service.add_listener(listener)

    def configure_account(
        self,
        domain: str = "sip.linphone.org",
        transport: str = "tls",
    ):
        """
        Configure the account of the core

        Parameters:
        - domain : (Optional) Domain of the account manager server (Default : sip.linphone.org)
        - transport : (Optional) Transport type (default : tls)
        """
        logger.debug("Configure the account of the Core")
        try:
            # Creates an AuthInfo object to store ProxyConfig credentials

            # Creates an AccountParams object that represents our SIP account
            account_params = self._core.create_account_params()
            account_params.identity_address = self._core.create_address(
                f"sip:{config.conferenceServer.conference_focus_user}@{config.conferenceServer.conference_focus_server_domain}"
            )
            account_params.server_address = self._core.create_address(
                f"sip:{domain};transport={transport}"
            )
            account_params.avpf_mode = linphone.AVPFMode.AVPFModeEnabled
            account_params.rtp_bundle_enabled = False
            # To be able to send/receive E2E encrypted messages
            account_params.lime_server_url = config.conferenceServer.lime_server_url
            account_params.register_enabled = False

            # Creates Account using AccountParams
            account = self._core.create_account(account_params)

            self._core.add_account(account)
            self._core.default_account = account

        except Exception as e:
            logger.error("Error while configure_account:: {0}".format(e))
            raise e

    def on_global_state_changed(self, core: Any, state: Any, message: str):
        """
        Callback when the global state of the core change.

        Parameters :
        - core : The core
        - state : The GlobalState of the core
        - message : The message to display
        """
        try:
            self.debug(
                "Core global state changed: {state} ({message})".format(
                    state=state, message=message
                )
            )
            if not self.coreIsOK and state == linphone.GlobalState.GlobalStateOn:
                self.coreIsOK = True

        except Exception as e:
            logger.error("Error while on_global_state_changed:: {0}".format(e))
            raise e

    # ------------------------------
    # --------- Manage core ---------
    # ------------------------------

    def debug(self, message: str):
        """
        Log a debug message

        Parameters:
        - message : The message to log
        """
        logger.info(message)
        self._logging_service.debug(message)

    def stop(self):
        """
        Stop the core
        """
        logger.info("Stop the Core")
        self._started = False
        self._core.stop()

    def kill(self, signum, frame):
        """
        Callback when a kill action is performed
        """
        self.stop()

    def start(self):
        """
        Start the core and iterate it in a new thread
        """
        logger.info("Starting Core")
        self._started = True
        self._core.start()

        logger.debug("Configure Core unlogged account")
        self.configure_account()

        logger.debug("Start interring in core")
        asyncio.create_task(self.interringCoreTask())

    async def interringCoreTask(self):
        while self._started:
            self._core.iterate()
            await asyncio.sleep(self.CORE_ITERATE_FREQUENCY)

    def iterate(self):
        """
        Iterate the core
        """
        self._core.iterate()

    # ------------------------------
    # --------- Conference ---------
    # ------------------------------

    def getConference(self, confID: str, userID: str) -> ConferenceInfo:
        """
        Get a conference referenced by its confID

        Parameters:
        - confID : The confID of the conference
        - userID: The userID of the user that want to perform the action

        Return: The ConferenceInfo founded in the server
        """
        logger.info(f"Retrieve the conference with the ID {confID}")
        try:
            conference = self._core.find_conference_information_from_ccmp_uri(confID)
            if not conference:
                logger.warning(f"Could not find conference for URI '{confID}'")
                raise HTTPException(
                    detail=f"Could not find conference for URI '{confID}'",
                    status_code=404,
                )
            conferenceURI = str(conference.uri.as_string_uri_only())
            xconIDReturn: str = str(conference.ccmp_uri)
            confIDReturn: str = xconIDReturn
            subject: str = str(conference.subject)
            organizerURI: str = str(conference.organizer.as_string_uri_only())
            description: Union[str, None] = (
                str(conference.description) if conference.description else None
            )
            conferenceTime: int = int(conference.date_time)
            duration: int = int(conference.duration)
            participant_infos = conference.participant_infos
            users: list[UserInfo] = []
            organizerID = fieldsUtils.createXCONUserIDFromSIPUserURI(organizerURI)
            icsUID: Union[str, None] = conference.ics_uid
            participants: list[str] = []
            (users, participants) = (
                self.getUsersInfoAndUsersIDFromLinphoneParticipantList(
                    participant_infos, organizerID
                )
            )
            # Check right to perform the action
            if userID not in participants:
                logger.warning(
                    f"User '{userID}' could not retrieve the '{confID}' conference because he is not in it"
                )
                raise HTTPException(
                    detail=self.BAD_RIGHTS_ERROR_MESSAGE,
                    status_code=status.HTTP_426_UPGRADE_REQUIRED,
                )

            conferenceInfo = ConferenceInfo(
                confId=confIDReturn,
                uri=conferenceURI,
                subject=subject,
                organizer=organizerID,
                description=description,
                conferenceTime=conferenceTime,
                duration=duration,
                users=users,
                icsUID=icsUID,
            )

            logger.info(f"Founded conference : {conferenceInfo}")

            return conferenceInfo

        except Exception as e:
            logger.error("Error while getConference: {0}".format(e))
            raise e

    async def createConferenceViaImplicitCloning(
        self, confInfo: ConferenceInfo, userID: str
    ) -> ConferenceInfo:
        """
        Create a conference cloning the parameters given

        Parameters:
        - confInfo : the conference information
        - userID : the ID of the user that create the conference

        Return: The conference information of the one created
        """
        logger.info("Core will try to create a conference via implicit cloning")
        try:
            # Create a conference info element
            logger.debug("Create a conference info element")
            creationConferenceInfo = self._factory.create_conference_info()

            if confInfo.confId is None:
                error_detail = "Could not create conference with no confID"
                logger.warning(error_detail)
                raise HTTPException(
                    detail=error_detail,
                    status_code=500,
                )

            # Set the information in the conference info
            logger.debug("Set the information in the conference info")
            creationConferenceInfo.date_time = confInfo.conferenceTime
            creationConferenceInfo.duration = confInfo.duration
            creationConferenceInfo.subject = confInfo.subject
            creationConferenceInfo.organizer = self._core.create_address(
                fieldsUtils.createSIPUserURIFromXCONUserID(userID)
            )
            if confInfo.description:
                creationConferenceInfo.description = confInfo.description
            creationConferenceInfo.ccmp_uri = fieldsUtils.generateXCONObjID(
                fieldsUtils.getServerDomainFromAutogenerateXCONObjID(confInfo.confId)
            )
            creationConferenceInfo.ics_uid = confInfo.icsUID
            # Create the participants
            for user in confInfo.users:
                participantURI = fieldsUtils.createSIPUserURIFromXCONUserID(user.id)
                participantAddress = self._factory.create_address(participantURI)
                participantInfo = self._factory.create_participant_info(
                    participantAddress
                )
                participantInfo.role = linphone.ParticipantRole.ParticipantRoleSpeaker
                creationConferenceInfo.add_participant(participantInfo)
            # Add chat capability
            creationConferenceInfo.set_capability(
                linphone.StreamType.StreamTypeText, True
            )

            # Create the conference through a conference scheduler
            logger.debug("Create the conference through a conference scheduler")
            conferenceSchedulerManager = LinphoneConferenceSchedulerManager(
                self._factory, self._core
            )
            await conferenceSchedulerManager.createConference(creationConferenceInfo)

            # Retrieve the information about the created conference
            xconIDReturn: str = str(creationConferenceInfo.ccmp_uri)
            conference = self._core.find_conference_information_from_ccmp_uri(
                xconIDReturn
            )
            if not conference:
                logger.warning(
                    f"Could not find conference after creation with URI '{xconIDReturn}'"
                )
                raise HTTPException(
                    detail=f"Could not find conference after creation with URI '{xconIDReturn}'",
                    status_code=500,
                )
            conferenceURI = str(conference.uri.as_string_uri_only())
            confIDReturn: str = xconIDReturn
            subject: str = str(conference.subject)
            organizerURI: str = str(conference.organizer.as_string_uri_only())
            description: Union[str, None] = (
                str(conference.description) if conference.description else None
            )
            conferenceTime: int = int(conference.date_time)
            duration: int = int(conference.duration)
            icsUID: Union[str, None] = conference.ics_uid
            participant_infos = conference.participant_infos
            users: list[UserInfo] = []
            organizerID = fieldsUtils.createXCONUserIDFromSIPUserURI(organizerURI)
            (users, _) = self.getUsersInfoAndUsersIDFromLinphoneParticipantList(
                participant_infos, organizerID
            )

            conferenceInfo = ConferenceInfo(
                confId=confIDReturn,
                uri=conferenceURI,
                subject=subject,
                organizer=organizerID,
                description=description,
                conferenceTime=conferenceTime,
                duration=duration,
                users=users,
                icsUID=icsUID,
            )

            logger.info(f"Created conference : {conferenceInfo}")

            return conferenceInfo

        except Exception as e:
            logger.error(
                "Error while createConferenceViaImplicitCloning:: {0}".format(e)
            )
            raise e

    def createConferenceViaExplicitCloning(self) -> ConferenceInfo:
        """
        Create a conference cloning an existing conference or blueprint

        Parameters:
        - confObjID : The ID of the conference

        Return: The conference information of the one created
        """
        logger.info("Core will try to create a conference via explicit cloning")
        raise HTTPException(
            detail="Could not create a conference via cloning on this server",
            status_code=400,
        )

    def createConferenceViaCloningDefaultBlueprint(self) -> ConferenceInfo:
        """
        Create a conference cloning the default blueprint of the server

        Return: The conference information of the one created
        """
        logger.info(
            "Core will try to create a conference via cloning default blueprint"
        )
        raise HTTPException(
            detail="Could not create a conference via cloning on this server",
            status_code=400,
        )

    async def deleteConference(self, confID: str, userID: str) -> None:
        """
        Delete a conference

        Parameters:
        - confID: The confID of the conference to delete
        - userID: The userID of the user that want to perform the action

        """
        logger.info(f"Delete the conference with the ID {confID}")
        try:
            # Find the conference
            conference = self._core.find_conference_information_from_ccmp_uri(confID)
            if not conference:
                logger.warning(f"Could not find conference for URI '{confID}'")
                raise HTTPException(
                    detail=f"Could not find conference for URI '{confID}'",
                    status_code=404,
                )

            # Check right to perform the action
            conferenceOrganizerID = fieldsUtils.createXCONUserIDFromSIPUserURI(
                conference.organizer.as_string_uri_only()
            )
            if userID != conferenceOrganizerID:
                logger.warning(
                    f"The user '{userID}' try to delete the conference '{confID}' but he is not the organizer ('{conferenceOrganizerID}')"
                )
                raise HTTPException(
                    detail=self.BAD_RIGHTS_ERROR_MESSAGE,
                    status_code=status.HTTP_426_UPGRADE_REQUIRED,
                )

            if (
                conference.state
                != linphone.ConferenceInfoState.ConferenceInfoStateCancelled
            ):
                # Use the conference scheduler to cancel the conference
                conferenceSchedulerManager = LinphoneConferenceSchedulerManager(
                    self._factory, self._core
                )
                await conferenceSchedulerManager.deleteConference(conference)

            # Delete the conference from the list
            logger.info("Try to delete the conference from the list")
            self._core.delete_conference_information(conference)
        except Exception as e:
            logger.error("Error while deleteConference:: {0}".format(e))
            raise e

    async def updateConference(
        self, confID: str, userID: str, confInfo: ConferenceInfo
    ) -> ConferenceInfo:
        """
        Update a conference with the given parameters

        Parameters:
        - confID: The confID of the conference
        - userID: The userID of the user that want to perform the action
        - confInfo: The conference information to update

        Return: The updated conference (all information)
        """
        logger.info(f"Update the conference with the ID {confID}")
        try:
            # Retrieve the conference
            xconID = confID
            conference = self._core.find_conference_information_from_ccmp_uri(xconID)
            if not conference:
                logger.warning(f"Could not find conference for URI '{xconID}'")
                raise HTTPException(
                    detail=f"Could not find conference for URI '{xconID}'",
                    status_code=404,
                )

            # Check right to perform the action
            conferenceOrganizerID = fieldsUtils.createXCONUserIDFromSIPUserURI(
                conference.organizer.as_string_uri_only()
            )
            if userID != conferenceOrganizerID:
                logger.warning(
                    f"The user '{userID}' try to update the '{confID}' conference but he is not the organizer ('{conferenceOrganizerID}')"
                )
                raise HTTPException(
                    detail=self.BAD_RIGHTS_ERROR_MESSAGE,
                    status_code=status.HTTP_426_UPGRADE_REQUIRED,
                )

            # Update the conference info object
            if confInfo.subject is not None and not confInfo.subject.strip() == "":
                conference.subject = confInfo.subject
            if confInfo.conferenceTime is not None:
                conference.date_time = confInfo.conferenceTime
            if confInfo.icsUID is not None:
                conference.ics_uid = confInfo.icsUID
            if confInfo.duration is not None:
                conference.duration = confInfo.duration
            if confInfo.description is not None:
                if confInfo.description.strip() == "":
                    conference.description = None
                else:
                    conference.description = confInfo.description
            if len(confInfo.users) > 0:
                self.changeUsersOfConference(conference, confInfo.users)

            # Set the conference info in the conference scheduler
            logger.debug("Update the conference through a conference scheduler")
            conferenceSchedulerManager = LinphoneConferenceSchedulerManager(
                self._factory, self._core
            )
            await conferenceSchedulerManager.updateConference(conference)

            # Convert the new conference to return it
            logger.info("Update success - create the return conference")
            conferenceURI = str(conference.uri.as_string_uri_only())
            xconIDReturn: str = str(conference.ccmp_uri)
            confIDReturn: str = xconIDReturn
            subject: str = str(conference.subject)
            organizerURI: str = str(conference.organizer.as_string_uri_only())
            description: Union[str, None] = (
                str(conference.description) if conference.description else None
            )
            conferenceTime: int = int(conference.date_time)
            duration: int = int(conference.duration)
            icsUID: Union[str, None] = conference.ics_uid
            participant_infos = conference.participant_infos
            users: list[UserInfo] = []
            organizerID = fieldsUtils.createXCONUserIDFromSIPUserURI(organizerURI)
            (users, _) = self.getUsersInfoAndUsersIDFromLinphoneParticipantList(
                participant_infos, organizerID
            )
            conferenceInfo = ConferenceInfo(
                confId=confIDReturn,
                uri=conferenceURI,
                subject=subject,
                organizer=organizerID,
                description=description,
                conferenceTime=conferenceTime,
                duration=duration,
                users=users,
                icsUID=icsUID,
            )
            logger.info(f"Updated conference : {conferenceInfo}")
            return conferenceInfo

        except Exception as e:
            logger.error("Error while updateConference: {0}".format(e))
            raise e

    # ------------------------------
    # --------- Conferences --------
    # ------------------------------

    def getConferenceList(
        self, userID: str, filters: ConferenceListSearchFilters
    ) -> list[ConferenceInfoSummary]:
        """
        Retrieve the conference list of the user using the filters

        Parameters:
        - filters : The filters to apply to search the conferences

        Return: A summary of all conferences matching the filters
        """
        logger.info(
            f"Retrieve a conference list with conferences matching the filters {filters}"
        )
        try:
            userAddress = fieldsUtils.createSIPUserURIFromXCONUserID(userID)
            address = self._factory.create_address(userAddress)
            if not address:
                logger.warning(f"Could not convert URI '{userAddress}' to an address")
                raise HTTPException(
                    detail=f"Could not convert URI '{userAddress}' to an address",
                    status_code=400,
                )
            conferences = self._core.get_conference_informations_with_participant(
                address
            )
            conferenceSummariesWithDate: list[tuple[int, ConferenceInfoSummary]] = []
            if conferences is None:
                logger.warning("Conferences list from core is None")
                raise HTTPException(status_code=500)

            for conference in conferences:
                xconID = conference.ccmp_uri
                if xconID is None:
                    logger.warning(
                        f"Conference {conference.uri.as_string_uri_only()} does not have a ccmp_uri - ignore it"
                    )
                    continue
                subject = str(conference.subject)
                description = (
                    str(conference.description) if conference.description else None
                )
                conferenceTime = int(conference.date_time)
                participants = list(
                    map(
                        (
                            lambda participant: (
                                fieldsUtils.createXCONUserIDFromSIPUserURI(
                                    participant.as_string_uri_only()
                                )
                            )
                        ),
                        conference.participants,
                    )
                )
                participants.append(
                    fieldsUtils.createXCONUserIDFromSIPUserURI(
                        conference.organizer.as_string_uri_only()
                    )
                )
                if (
                    filters.searchUserId is not None
                    and filters.searchUserId not in participants
                ):
                    continue
                if (
                    filters.searchTitle is not None
                    and filters.searchTitle not in subject
                ):
                    continue
                # Store tuple of (date_time, ConferenceInfoSummary)
                conferenceSummariesWithDate.append(
                    (
                        conferenceTime,
                        ConferenceInfoSummary(
                            confId=xconID, subject=subject, description=description
                        ),
                    )
                )
            # Sort by date_time
            conferenceSummariesWithDate.sort(key=lambda x: x[0])
            return [summary for _, summary in conferenceSummariesWithDate]

        except Exception as e:
            logger.error("Error while getConferenceList:: {0}".format(e))
            raise e

    # ------------------------------
    # ------------ User ------------
    # ------------------------------

    async def createConferenceUser(
        self, confID: str, userID: str, userInfo: UserInfo
    ) -> None:
        """
        Create a conference user referenced by its confID and userID

        Parameters:
        - confID : The confID of the conference
        - userID: The userID of the user that want to perform the action
        - userInfo : The userInfo of the user
        """
        logger.info(
            f"Create the user '{userInfo.id}' in the conference '{confID}' with the following parameters: {userInfo}"
        )
        try:
            # Retrieve the conference
            conference = self._core.find_conference_information_from_ccmp_uri(confID)
            if not conference:
                logger.warning(f"Could not find conference for URI '{confID}'")
                raise HTTPException(
                    detail=f"Could not find conference for URI '{confID}'",
                    status_code=404,
                )

            # Check right to perform the action
            conferenceOrganizerID = fieldsUtils.createXCONUserIDFromSIPUserURI(
                conference.organizer.as_string_uri_only()
            )
            if userID != conferenceOrganizerID:
                logger.warning(
                    f"The user '{userID}' try to create a '{confID}' conference user but he is not the organizer ({conferenceOrganizerID})"
                )
                raise HTTPException(
                    detail=self.BAD_RIGHTS_ERROR_MESSAGE,
                    status_code=status.HTTP_426_UPGRADE_REQUIRED,
                )

            # Find the participant in the conference
            participantURI = fieldsUtils.createSIPUserURIFromXCONUserID(userInfo.id)
            participantAddress = self._factory.create_address(participantURI)
            if not participantAddress:
                logger.warning(
                    f"Could not convert URI '{participantURI}' to an address"
                )
                raise HTTPException(
                    detail=f"Could not convert URI '{participantURI}' to an address",
                    status_code=400,
                )
            participant = conference.find_participant(participantAddress)
            if participant is not None:
                logger.warning(
                    "Could not add a user that already exist in the conference"
                )
                raise HTTPException(
                    detail="Could not add a user that already exist in the conference",
                    status_code=400,
                )

            # Some checks
            if userInfo.isOrganizer and userInfo.id != conferenceOrganizerID:
                logger.warning("Could not change the organizer of a conference")
                raise HTTPException(
                    detail="Could not change the organizer of a conference",
                    status_code=400,
                )

            # Create the participant in the conference
            participantInfo = self._factory.create_participant_info(participantAddress)
            participantInfo.role = linphone.ParticipantRole.ParticipantRoleSpeaker
            conference.add_participant(participantInfo)

            # Set the conference info in the conference scheduler
            logger.debug("Update the conference through a conference scheduler")
            conferenceSchedulerManager = LinphoneConferenceSchedulerManager(
                self._factory, self._core
            )
            await conferenceSchedulerManager.updateConference(conference)

        except Exception as e:
            logger.error("Error while createConferenceUser: {0}".format(e))
            raise e

    def getConferenceUser(
        self, confID: str, userID: str, searchUserID: str
    ) -> UserInfo:
        """
        Get a conference user referenced by its confID and userID

        Parameters:
        - confID : The confID of the conference
        - userID: The userID of the user that want to perform the action
        - searchUserID : The userID of the user to search

        Return: The UserInfo founded in the server
        """
        logger.info(f"Retrieve the user '{searchUserID}' in the conference '{confID}'")
        try:
            conference = self._core.find_conference_information_from_ccmp_uri(confID)
            if not conference:
                logger.warning(f"Could not find conference for URI '{confID}'")
                raise HTTPException(
                    detail=f"Could not find conference for URI '{confID}'",
                    status_code=404,
                )
            participant_infos = conference.participant_infos
            conferenceOrganizerSIPURI = str(conference.organizer.as_string_uri_only())
            conferenceOrganizerID = fieldsUtils.createXCONUserIDFromSIPUserURI(
                conferenceOrganizerSIPURI
            )
            returnParticipant: Union[UserInfo, None] = None
            participants: list[str] = []
            for participant_info in participant_infos:
                foundedUserSIPURI = str(participant_info.address.as_string_uri_only())
                foundedUserID = fieldsUtils.createXCONUserIDFromSIPUserURI(
                    foundedUserSIPURI
                )
                participants.append(foundedUserID)
                if foundedUserID == searchUserID:
                    returnParticipant = UserInfo(
                        id=foundedUserID,
                        sipURI=foundedUserSIPURI,
                        role=linphoneParticipantRoleToParticipantRole(
                            participant_info.role
                        ),
                        isParticipant=True,
                        isOrganizer=foundedUserID == conferenceOrganizerID,
                    )
                    break
            if conferenceOrganizerID == searchUserID and not returnParticipant:
                returnParticipant = UserInfo(
                    id=conferenceOrganizerID,
                    sipURI=conferenceOrganizerSIPURI,
                    role=ParticipantRole.ParticipantRoleUnknown,
                    isParticipant=False,
                    isOrganizer=True,
                )

            if not (userID in participants or userID == conferenceOrganizerID):
                logger.warning(
                    f"User '{userID}' could not retrieve a '{confID}' conference user because he is not in it"
                )
                raise HTTPException(
                    detail=self.BAD_RIGHTS_ERROR_MESSAGE,
                    status_code=status.HTTP_426_UPGRADE_REQUIRED,
                )
            if returnParticipant is None:
                logger.warning(
                    f"Could not find user '{searchUserID}' in conference '{confID}'"
                )
                raise HTTPException(
                    detail=f"Could not find user '{searchUserID}' in conference '{confID}'",
                    status_code=404,
                )
            return returnParticipant
        except Exception as e:
            logger.error("Error while getConferenceUserList:: {0}".format(e))
            raise e

    async def updateConferenceUser(
        self, confID: str, userID: str, userInfo: UserInfo
    ) -> None:
        """
        Update a conference user referenced by its confID and userInfo address

        Parameters:
        - confID : The confID of the conference
        - userID : The userID of the user that want to perform the action
        - userInfo : The userInfo of the user to update
        """
        logger.info(
            f"Update the user '{userInfo.id}' in the conference '{confID}' with the following parameters: {userInfo}"
        )
        try:
            # Retrieve the conference
            conference = self._core.find_conference_information_from_ccmp_uri(confID)
            if not conference:
                logger.warning(f"Could not find conference for URI '{confID}'")
                raise HTTPException(
                    detail=f"Could not find conference for URI '{confID}'",
                    status_code=404,
                )

            # Check right to perform the action
            conferenceOrganizerID = fieldsUtils.createXCONUserIDFromSIPUserURI(
                conference.organizer.as_string_uri_only()
            )
            if userID != conferenceOrganizerID:
                logger.warning(
                    f"The user {userID} try to update a {confID} conference user but is not the organizer ({conferenceOrganizerID})"
                )
                raise HTTPException(
                    detail=self.BAD_RIGHTS_ERROR_MESSAGE,
                    status_code=status.HTTP_426_UPGRADE_REQUIRED,
                )

            # Find the participant in the conference
            participantURI = fieldsUtils.createSIPUserURIFromXCONUserID(userInfo.id)
            participantAddress = self._factory.create_address(participantURI)
            if not participantAddress:
                logger.warning(
                    f"Could not convert URI '{participantURI}' to an address"
                )
                raise HTTPException(
                    detail=f"Could not convert URI '{participantURI}' to an address",
                    status_code=400,
                )
            participant = conference.find_participant(participantAddress)
            if participant is None and userInfo.id != conferenceOrganizerID:
                logger.warning(
                    f"Could not find the user with URI '{participantURI}' in the conference"
                )
                raise HTTPException(
                    detail=f"Could not find the user with URI '{participantURI}' in the conference",
                    status_code=404,
                )
            # Some checks
            if (
                userInfo.isOrganizer
                and userInfo.id
                != fieldsUtils.createXCONUserIDFromSIPUserURI(
                    conference.organizer.as_string_uri_only()
                )
            ):
                logger.warning("Could not change the organizer of a conference")
                raise HTTPException(
                    detail="Could not change the organizer of a conference",
                    status_code=400,
                )

            # Update the participant in the conference
            if participant is None:
                participantInfo = self._factory.create_participant_info(
                    participantAddress
                )
                participantInfo.role = linphone.ParticipantRole.ParticipantRoleSpeaker
                conference.add_participant(participantInfo)
            elif (
                not userInfo.isParticipant and len(conference.participant_infos) <= 1
            ):  # Do not delete last participant
                logger.warning("Could not delete last participant of a conference")
                raise HTTPException(
                    detail=self.MINIMUM_PARTICIPANT_ERROR_MESSAGE, status_code=400
                )
            else:
                participant.role = linphone.ParticipantRole.ParticipantRoleSpeaker
                conference.update_participant(participant)

            # Set the conference info in the conference scheduler
            logger.debug("Update the conference through a conference scheduler")
            conferenceSchedulerManager = LinphoneConferenceSchedulerManager(
                self._factory, self._core
            )
            await conferenceSchedulerManager.updateConference(conference)

        except Exception as e:
            logger.error("Error while createConferenceUser: {0}".format(e))
            raise e

    async def deleteConferenceUser(
        self, confID: str, userID: str, deleteUserID: str
    ) -> None:
        """
        Delete a conference user referenced by its confID and userID

        Parameters:
        - confID : The confID of the conference
        - userID : The userID of the user that perform the action
        - deleteUserID: The userID of the user to delete
        """
        logger.info(f"Delete the user '{deleteUserID}' in the conference '{confID}'")
        try:
            # Retrieve the conference
            conference = self._core.find_conference_information_from_ccmp_uri(confID)
            if not conference:
                logger.warning(f"Could not find conference for URI '{confID}'")
                raise HTTPException(
                    detail=f"Could not find conference for URI '{confID}'",
                    status_code=404,
                )

            # Check right to perform the action
            conferenceOrganizerID = fieldsUtils.createXCONUserIDFromSIPUserURI(
                conference.organizer.as_string_uri_only()
            )
            if userID != conferenceOrganizerID:
                logger.warning(
                    f"The user '{userID}' try to delete a '{confID}' conference user but he is not the organizer ('{conferenceOrganizerID}')"
                )
                raise HTTPException(
                    detail=self.BAD_RIGHTS_ERROR_MESSAGE,
                    status_code=status.HTTP_426_UPGRADE_REQUIRED,
                )

            # Find the participant in the conference
            participantURI = fieldsUtils.createSIPUserURIFromXCONUserID(deleteUserID)
            participantAddress = self._factory.create_address(participantURI)
            if not participantAddress:
                logger.warning(
                    f"Could not convert URI '{participantURI}' to an address"
                )
                raise HTTPException(
                    detail=f"Could not convert URI '{participantURI}' to an address",
                    status_code=400,
                )
            participant = conference.find_participant(participantAddress)
            if participant is None:
                logger.warning(
                    f"Could not find the user with URI '{participantURI}' in the conference"
                )
                raise HTTPException(
                    detail=f"Could not find the user with URI '{participantURI}' in the conference",
                    status_code=404,
                )

            # Some checks
            if deleteUserID == conferenceOrganizerID:
                logger.warning("Could not delete the organizer of a conference")
                raise HTTPException(
                    detail="Could not delete the organizer of a conference",
                    status_code=400,
                )
            if len(conference.participant_infos) <= 1:  # Do not delete last participant
                logger.warning("Could not delete last participant of a conference")
                raise HTTPException(
                    detail=self.MINIMUM_PARTICIPANT_ERROR_MESSAGE, status_code=400
                )

            # Delete the participant in the conference
            conference.remove_participant(participantAddress)

            # Set the conference info in the conference scheduler
            logger.debug("Update the conference through a conference scheduler")
            conferenceSchedulerManager = LinphoneConferenceSchedulerManager(
                self._factory, self._core
            )
            await conferenceSchedulerManager.updateConference(conference)

        except Exception as e:
            logger.error("Error while createConferenceUser: {0}".format(e))
            raise e

    # ------------------------------
    # ------------ Users -----------
    # ------------------------------

    def getConferenceUserList(self, confID: str, userID: str) -> list[UserInfo]:
        """
        Retrieve the conference user list referenced by its confID

        Parameters:
        - confID : The confID of the conference
        - userID
        """
        logger.info(f"Retrieve the user list of the conference '{confID}'")
        try:
            conference = self._core.find_conference_information_from_ccmp_uri(confID)
            if not conference:
                logger.warning(f"Could not find conference for URI '{confID}'")
                raise HTTPException(
                    detail=f"Could not find conference for URI '{confID}'",
                    status_code=404,
                )
            participant_infos = conference.participant_infos
            users: list[UserInfo] = []
            organizerSIPURI = str(conference.organizer.as_string_uri_only())
            organizerID = fieldsUtils.createXCONUserIDFromSIPUserURI(organizerSIPURI)
            participants: list[str] = []
            (users, participants) = (
                self.getUsersInfoAndUsersIDFromLinphoneParticipantList(
                    participant_infos, organizerID
                )
            )
            if userID not in participants:
                logger.warning(
                    f"User '{userID}' could not retrieve the '{confID}' conference user list because he is not in it"
                )
                raise HTTPException(
                    detail=self.BAD_RIGHTS_ERROR_MESSAGE,
                    status_code=status.HTTP_426_UPGRADE_REQUIRED,
                )

            logger.info(f"Founded user list: {users}")
            return users
        except Exception as e:
            logger.error("Error while getConferenceUserList:: {0}".format(e))
            raise e

    async def updateConferenceUserList(
        self, confID: str, userID: str, usersInfoList: list[UserInfo]
    ) -> None:
        """
        Update the conference user list referenced by its confID

        Parameters:
        - confID : The confID of the conference
        - userID : The userID of the user that perform the action
        - usersInfoList : The list of the users to apply to the conference
        """
        logger.info(
            f"Update the user list of the conference '{confID}' with {usersInfoList}"
        )

        try:
            # Retrieve the conference
            conference = self._core.find_conference_information_from_ccmp_uri(confID)
            if not conference:
                logger.warning(f"Could not find conference for URI '{confID}'")
                raise HTTPException(
                    detail=f"Could not find conference for URI '{confID}'",
                    status_code=404,
                )

            # Check right to perform the action
            conferenceOrganizerID = fieldsUtils.createXCONUserIDFromSIPUserURI(
                conference.organizer.as_string_uri_only()
            )
            if userID != conferenceOrganizerID:
                logger.warning(
                    f"The user '{userID}' try to update the '{confID}' conference user list but he is not the organizer ({conferenceOrganizerID})"
                )
                raise HTTPException(
                    detail=self.BAD_RIGHTS_ERROR_MESSAGE,
                    status_code=status.HTTP_426_UPGRADE_REQUIRED,
                )

            # Some checks
            self.changeUsersOfConference(conference, usersInfoList)

            # Set the conference info in the conference scheduler
            logger.debug("Update the conference through a conference scheduler")
            conferenceSchedulerManager = LinphoneConferenceSchedulerManager(
                self._factory, self._core
            )
            await conferenceSchedulerManager.updateConference(conference)
        except Exception as e:
            logger.error("Error while createConferenceUser: {0}".format(e))
            raise e

    # ------------------------------
    # ------------ Utils -----------
    # ------------------------------

    def getUsersInfoAndUsersIDFromLinphoneParticipantList(
        self, participantList: list[Any], organizerID: str
    ) -> Tuple[list[UserInfo], list[str]]:
        usersID: list[str] = []
        usersInfo: list[UserInfo] = []
        doesOrganizerIsParticipant: bool = False
        try:
            for participant in participantList:
                userSIPURI = str(participant.address.as_string_uri_only())
                userID = fieldsUtils.createXCONUserIDFromSIPUserURI(userSIPURI)
                usersID.append(userID)
                if userID == organizerID:
                    doesOrganizerIsParticipant = True
                    usersInfo.append(
                        UserInfo(
                            id=userID,
                            sipURI=userSIPURI,
                            role=linphoneParticipantRoleToParticipantRole(
                                participant.role
                            ),
                            isParticipant=True,
                            isOrganizer=True,
                        )
                    )

                else:
                    usersInfo.append(
                        UserInfo(
                            id=userID,
                            sipURI=userSIPURI,
                            role=linphoneParticipantRoleToParticipantRole(
                                participant.role
                            ),
                            isParticipant=True,
                            isOrganizer=False,
                        )
                    )
            if not doesOrganizerIsParticipant:
                usersInfo.append(
                    UserInfo(
                        id=organizerID,
                        sipURI=fieldsUtils.createSIPUserURIFromXCONUserID(organizerID),
                        role=ParticipantRole.ParticipantRoleUnknown,
                        isParticipant=False,
                        isOrganizer=True,
                    )
                )
            usersID.append(organizerID)
            return (usersInfo, usersID)

        except Exception as e:
            raise e

    def changeUsersOfConference(
        self,
        conference: Any,
        users: list[UserInfo],
    ):
        try:
            participantsInfoList: list[Any] = []
            for userInfo in users:
                if (
                    userInfo.isOrganizer
                    and userInfo.id
                    != fieldsUtils.createXCONUserIDFromSIPUserURI(
                        conference.organizer.as_string_uri_only()
                    )
                ):
                    logger.warning("Could not change the organizer of a conference")
                    raise HTTPException(
                        detail="Could not change the organizer of a conference",
                        status_code=400,
                    )
                if userInfo.isParticipant:
                    participantURI = fieldsUtils.createSIPUserURIFromXCONUserID(
                        userInfo.id
                    )
                    participantAddress = self._factory.create_address(participantURI)
                    participantInfo = self._factory.create_participant_info(
                        participantAddress
                    )
                    participantInfo.role = (
                        linphone.ParticipantRole.ParticipantRoleSpeaker
                    )
                    participantsInfoList.append(participantInfo)
            conference.participant_infos = participantsInfoList
        except Exception as e:
            raise e
