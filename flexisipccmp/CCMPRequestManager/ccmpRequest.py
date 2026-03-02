# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

from dataclasses import dataclass
from enum import Enum
from typing import Union
from lxml import etree as LET
from flexisipccmp.Utils.TypeUtils import TwoWayUniqueMap


class CCMPRequestType(str, Enum):
    blueprintsRequest = "blueprintsRequest"
    blueprintRequest = "blueprintRequest"
    confsRequest = "confsRequest"
    confRequest = "confRequest"
    usersRequest = "usersRequest"
    userRequest = "userRequest"
    sidebarsByValRequest = "sidebarsByValRequest"
    sidebarByValRequest = "sidebarByValRequest"
    sidebarsByRefRequest = "sidebarsByRefRequest"
    sidebarByRefRequest = "sidebarByRefRequest"
    extendedRequest = "extendedRequest"
    optionsRequest = "optionsRequest"


CCMPRequestTypeAttribute = TwoWayUniqueMap(
    {
        CCMPRequestType.blueprintsRequest: "ccmp-blueprints-request-message-type",
        CCMPRequestType.blueprintRequest: "ccmp-blueprint-request-message-type",
        CCMPRequestType.confsRequest: "ccmp-confs-request-message-type",
        CCMPRequestType.confRequest: "ccmp-conf-request-message-type",
        CCMPRequestType.usersRequest: "ccmp-users-request-message-type",
        CCMPRequestType.userRequest: "ccmp-user-request-message-type",
        CCMPRequestType.sidebarsByValRequest: "ccmp-sidebarsByVal-request-message-type",
        CCMPRequestType.sidebarByValRequest: "ccmp-sidebarByVal-request-message-type",
        CCMPRequestType.sidebarsByRefRequest: "ccmp-sidebarsByRef-request-message-type",
        CCMPRequestType.sidebarByRefRequest: "ccmp-sidebarByRef-request-message-type",
        CCMPRequestType.extendedRequest: "ccmp-extended-request-message-type",
        CCMPRequestType.optionsRequest: "ccmp-options-request-message-type",
    }
)

CCMPResponseTypeAttribute = {
    CCMPRequestType.blueprintsRequest: "ccmp:ccmp-blueprints-response-message-type",
    CCMPRequestType.blueprintRequest: "ccmp:ccmp-blueprint-response-message-type",
    CCMPRequestType.confsRequest: "ccmp:ccmp-confs-response-message-type",
    CCMPRequestType.confRequest: "ccmp:ccmp-conf-response-message-type",
    CCMPRequestType.usersRequest: "ccmp:ccmp-users-response-message-type",
    CCMPRequestType.userRequest: "ccmp:ccmp-user-response-message-type",
    CCMPRequestType.sidebarsByValRequest: "ccmp:ccmp-sidebars-by-val-response-message-type",
    CCMPRequestType.sidebarByValRequest: "ccmp:ccmp-sidebar-by-val-response-message-type",
    CCMPRequestType.sidebarsByRefRequest: "ccmp:ccmp-sidebars-by-ref-response-message-type",
    CCMPRequestType.sidebarByRefRequest: "ccmp:ccmp-sidebar-by-ref-response-message-type",
    CCMPRequestType.extendedRequest: "ccmp:ccmp-extended-response-message-type",
    CCMPRequestType.optionsRequest: "ccmp:ccmp-options-response-message-type",
}


class CCMPOperation(str, Enum):
    create = "create"
    retrieve = "retrieve"
    update = "update"
    delete = "delete"


@dataclass
class CCMPRequest:
    """
    A representation of a CCPM Request
    - typeOfRequest : The request type
    - request : (optional) lxml element representation of the request
    - operation : (optional) The operation associated to the request
    - subject : (optional) The subject
    - confUserId : (optional) ID of the user
    - confObjid : (optional) ID of the object
    - conferencePassword : (optional) Password of the conference
    """

    typeOfRequest: CCMPRequestType
    request: Union[LET._Element, None] = None
    operation: Union[CCMPOperation, None] = None
    subject: Union[LET._Element, None] = None
    confUserId: Union[str, None] = None
    confObjId: Union[str, None] = None
    conferencePassword: Union[str, None] = None

    def __str__(self) -> str:
        return f"{'{'}typeOfRequest: {self.typeOfRequest}; request: {self.request.__str__()}; operation: {self.operation.value if self.operation else None}; subject: {self.subject}; confUserId: {self.confUserId}; confObjId: {self.confObjId}; conferencePassword: {self.conferencePassword}{'}'}"


@dataclass
class CCMPResponse:
    """
    A representation of a CCMP Response
    - confUserID : ID of the user
    - responseCode : Code of response (see RFC6503 for signification)
    - typeOfRequest : (optional) The request type
    - responseString : (optional) Details about the response
    - confObjID : (optional) ID of the object
    - operation : (optional) The operation associated to the request
    - version : (optional) Version of the object
    - response : (optional) lxml element representation of the response
    """

    confUserID: Union[str, None]
    responseCode: int
    typeOfRequest: Union[CCMPRequestType, None]
    responseString: Union[str, None] = None
    confObjID: Union[str, None] = None
    operation: Union[CCMPOperation, None] = None
    version: Union[int, None] = None
    response: Union[LET._Element, None] = None

    def __str__(self) -> str:
        return f"{'{'}confUserID: {self.confUserID}; responseCode: {self.responseCode}; typeOfRequest: {self.typeOfRequest}; responseString: {self.responseString}; confObjID: {self.confObjID}; operation: {self.operation.__str__()}; version: {self.version}; response: {self.response}{'}'}"
