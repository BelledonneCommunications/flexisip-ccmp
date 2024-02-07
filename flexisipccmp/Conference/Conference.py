# Copyright (C) 2010-2024 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

from enum import Enum
from typing import Any
from pydantic import BaseModel
import linphone


class ParticipantRole(str, Enum):
    ParticipantRoleSpeaker = 0
    ParticipantRoleListener = 1
    ParticipantRoleUnknown = 2


class UserInfo(BaseModel):
    """
    Define the information for a Conference user
    - id : ID of the user
    - role : Role of the user
    - isParticipant : does the user is a participant
    - isOrganizer : does the user is the organizer
    """

    id: str
    role: ParticipantRole
    isParticipant: bool
    isOrganizer: bool


class ConferenceInfo(BaseModel):
    """
    Define the information about a conference
    - confId: (Optional) ID of the conference
    - uri: (Optional)
    - subject: (Optional) name of the conference
    - organizer: (Optional) URI of the organizer
    - description: (Optional) Description with more information than the subject
    - conferenceTime: (Optional) Timestamp start time of the conference
    - duration: Duration of the conference in minutes
    - users: List of the user that will be in the conference
    """

    confId: str | None = None
    uri: str | None = None
    subject: str | None = None
    organizer: str | None = None  # organizer = address
    description: str | None = None
    conferenceTime: int | None = None
    duration: int | None = None
    users: list[UserInfo]


class ConferenceListSearchFilters(BaseModel):
    """
    The filters with what we can search a conference
    - searchTitle: (Optional) What does the title should contain
    - searchUserID: (Optional) The exact userId of a user (ex: toto)
    """

    searchTitle: str | None = None
    searchUserId: str | None = None


class ConferenceInfoSummary(BaseModel):
    """
    Define the information about a conference
    - confId : ID of the conference
    - subject : name of the conference
    - description : (Optional) Description with more information than the subject
    """

    confId: str
    subject: str
    description: str | None = None


def linphoneParticipantRoleToParticipantRole(role: Any) -> ParticipantRole:
    """
    Convert a linphone ParticipantRole to a ParticipantRole

    Parameters:
    - role: The linphone ParticipantRole

    Return: The ParticipantRole if a equivalent has been founded, ParticipantRoleUnknown otherwise
    """
    if role == linphone.ParticipantRole.ParticipantRoleSpeaker:
        return ParticipantRole.ParticipantRoleSpeaker
    if role == linphone.ParticipantRole.ParticipantRoleListener:
        return ParticipantRole.ParticipantRoleListener
    if role == linphone.ParticipantRole.ParticipantRoleUnknown:
        return ParticipantRole.ParticipantRoleUnknown
    return ParticipantRole.ParticipantRoleUnknown
