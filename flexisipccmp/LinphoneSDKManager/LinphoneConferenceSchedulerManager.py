# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Any
import asyncio
from fastapi import HTTPException, status
import linphone
import logging

logger = logging.getLogger(__name__)


class LinphoneConferenceSchedulerManager:
    """
    Class that manage a SDK Conference Scheduler
    Use a new conferenceScheduler for each operation on a conference.
    """

    CONFERENCE_SCHEDULER_TIMEOUT = 15  # seconds
    CONFERENCE_SCHEDULER_TIMEOUT_MESSAGE = (
        "Internal server timeout while doing operation"
    )

    _conferenceSchedulerEvent: asyncio.Event
    _conferenceScheduler: Any
    _conferenceSchedulerState: Any
    _conferenceSchedulerListener: Any

    def __init__(self, factory: Any, core: Any):
        logger.debug("Create a new LinphoneConferenceSchedulerManager")
        self._conferenceSchedulerEvent = asyncio.Event()

        # Create the conference scheduler
        logger.debug("Create the conference scheduler")
        self._conferenceScheduler = core.create_db_conference_scheduler(
            core.default_account
        )

        # Create a conference scheduler listener
        logger.debug("Create a conference scheduler listener")
        self._conferenceSchedulerListener = (
            factory.create_conference_scheduler_listener()
        )
        self._conferenceSchedulerListener.on_state_changed = (
            self.on_conference_scheduler_state_change
        )
        self._conferenceSchedulerListener.on_invitations_sent = self.on_invitations_sent
        self._conferenceScheduler.add_listener(self._conferenceSchedulerListener)

    def on_conference_scheduler_state_change(
        self, conferenceScheduler: Any, state: Any
    ):
        try:
            logger.debug(
                f"Conf Scheduler global state changed: {state}".format(state=state)
            )
            self._conferenceSchedulerState = state
            if (
                state == linphone.ConferenceSchedulerState.ConferenceSchedulerStateError
                or state
                == linphone.ConferenceSchedulerState.ConferenceSchedulerStateReady
            ):
                logger.debug("Release event")
                self._conferenceSchedulerEvent.set()

        except Exception as e:
            logger.error(
                "Error while on_conference_scheduler_state_change:: {0}".format(e)
            )
            self._conference_scheduler_operation_success = False
            if not self._conferenceSchedulerEvent.is_set():
                self._conferenceSchedulerEvent.set()
            raise e

    def on_invitations_sent(self, conferenceScheduler: Any, addresses: Any):
        try:
            logger.debug(
                f"Conf Scheduler invitation send to: {addresses}".format(
                    addresses=addresses
                )
            )
        except Exception as e:
            logger.error("Error while on_invitations_sent:: {0}".format(e))
            raise e

    # ------------------------------
    # --------- Operations ---------
    # ------------------------------

    async def createConference(self, linphoneConferenceInfo: Any) -> None:
        """
        Schedule a new conference

        Parameters:
        - linphoneConferenceInfo: A linphone conference info object

        Raise: HTTPException if creation has failed
        """
        try:
            self._conferenceScheduler.info = linphoneConferenceInfo
            logger.debug("Wait for event")
            try:
                await asyncio.wait_for(
                    self._conferenceSchedulerEvent.wait(),
                    self.CONFERENCE_SCHEDULER_TIMEOUT,
                )
            except asyncio.TimeoutError:
                logger.error("Wait too long from conference scheduler")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=self.CONFERENCE_SCHEDULER_TIMEOUT_MESSAGE,
                )
            if (
                self._conferenceSchedulerState is None
                or self._conferenceSchedulerState
                == linphone.ConferenceSchedulerState.ConferenceSchedulerStateError
                or self._conferenceScheduler.info.uri is None
            ):
                raise HTTPException(
                    detail="Unexpected error while creating the conference",
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )
        except Exception as e:
            raise e

    async def updateConference(self, linphoneConferenceInfo: Any):
        try:
            self._conferenceScheduler.info = linphoneConferenceInfo
            try:
                await asyncio.wait_for(
                    self._conferenceSchedulerEvent.wait(),
                    self.CONFERENCE_SCHEDULER_TIMEOUT,
                )
            except asyncio.TimeoutError:
                logger.error("Wait too long from conference scheduler")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=self.CONFERENCE_SCHEDULER_TIMEOUT_MESSAGE,
                )
            if (
                self._conferenceSchedulerState is None
                or self._conferenceSchedulerState
                == linphone.ConferenceSchedulerState.ConferenceSchedulerStateError
                or self._conferenceScheduler.info.uri is None
            ):
                raise HTTPException(
                    detail="Unexpected error while updating the conference",
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )
        except Exception as e:
            raise e

    async def deleteConference(self, linphoneConferenceInfo: Any):
        try:
            self._conferenceScheduler.cancel_conference(linphoneConferenceInfo)
            logger.debug("Wait for event")
            try:
                await asyncio.wait_for(
                    self._conferenceSchedulerEvent.wait(),
                    self.CONFERENCE_SCHEDULER_TIMEOUT,
                )
            except asyncio.TimeoutError:
                logger.error("Wait too long from conference scheduler")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=self.CONFERENCE_SCHEDULER_TIMEOUT_MESSAGE,
                )
            if (
                self._conferenceSchedulerState is None
                or self._conferenceSchedulerState
                == linphone.ConferenceSchedulerState.ConferenceSchedulerStateError
                or self._conferenceScheduler.info.uri is None
            ):
                raise HTTPException(
                    detail="Unexpected error while deleting the conference",
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )
        except Exception as e:
            raise e
