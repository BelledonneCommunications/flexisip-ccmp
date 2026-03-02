# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

from enum import Enum
from typing import Any, Union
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
    - sipURI: URI of the user
    - role : Role of the user
    - isParticipant : does the user is a participant
    - isOrganizer : does the user is the organizer
    """

    id: str
    sipURI: Union[str, None]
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
    - icsUID: UID of the associated ics
    - users: List of the user that will be in the conference
    """

    confId: Union[str, None] = None
    uri: Union[str, None] = None
    subject: Union[str, None] = None
    organizer: Union[str, None] = None  # organizer = address
    description: Union[str, None] = None
    conferenceTime: Union[int, None] = None
    duration: Union[int, None] = None
    icsUID: Union[str, None] = None
    users: list[UserInfo]


class ConferenceListSearchFilters(BaseModel):
    """
    The filters with what we can search a conference
    - searchTitle: (Optional) What does the title should contain
    - searchUserID: (Optional) The exact userId of a user (ex: toto)
    """

    searchTitle: Union[str, None] = None
    searchUserId: Union[str, None] = None


class ConferenceInfoSummary(BaseModel):
    """
    Define the information about a conference
    - confId : ID of the conference
    - subject : name of the conference
    - description : (Optional) Description with more information than the subject
    """

    confId: str
    subject: str
    description: Union[str, None] = None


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
