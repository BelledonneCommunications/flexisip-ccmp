# Copyright (C) 2010-2024 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import os
import re
from io import BytesIO
from typing import Annotated, Any, Sequence, Union
from lxml import etree as LET
from fastapi import APIRouter, Depends, HTTPException, Request, Response, params
from fastapi_utils.cbv import cbv
from flexisipccmp.CCMPRequestManager.ccmpRequest import CCMPRequest, CCMPResponse
from flexisipccmp.CCMPRequestManager.ccmpRequestManager import processCCMPRequest
from flexisipccmp.Utils.FieldsUtils import FieldsUtils
from flexisipccmp.Utils.ConfigUtils import AppConfig
from flexisipccmp.LinphoneSDKManager.LinphoneSDKManager import SDKManager
from flexisipccmp.Utils.XML_Checker import XMLChecker
from flexisipccmp.customExceptions import HTTPCCMPException
import logging

logger = logging.getLogger(__name__)


from flexisipccmp.Routers.dependencies import (
    AuthenticatePayloadChecker,
    check_ccmp_post_header,
)
from ..Utils.XML_Convertor import (
    getCCMPRequestFromXML,
    getXMLFromCCMPResponse,
)

router = APIRouter()


class CCMPResponseType(Response):
    media_type = "application/ccmp+xml"


@cbv(router)
class XMLRouter:
    """
    A class to create an router for FastAPI. This router respond to CCMP XML request.
    It need a SDKManager to contact the linphone sdk when a request is received.
    """

    CONF_USER_ID_DOC_DESCRIPTION = (
        "- confUserID: Your xcon user id (replace 'sip:' in your sip address by 'xcon-userid:')"
    )
    CONF_VERSION_DOC_DESCRIPTION = (
        "- version: Version of the conference - Not used for the moment (automatically set to '1')"
    )

    def __init__(
        self, sdkManager: SDKManager, config: AppConfig, authenticatePayloadChecker: Union[AuthenticatePayloadChecker, None]
    ):
        path = os.path.dirname(os.path.abspath(__file__))
        logger.debug("Create a new XML Router")
        self._sdkManager = sdkManager

        # Create dependencies of router
        dependencies: Sequence[params.Depends] = [Depends(check_ccmp_post_header)]
        router.dependencies = dependencies

        fieldsUtils = FieldsUtils(config)

        self._authenticatePayloadChecker = authenticatePayloadChecker

        # Load Request Examples
        with open(path + "/../GeneratedDocExamples/Request/retrieve_conference.xml") as f:
            retrieveConfEx = f.read()
        with open(path + "/../GeneratedDocExamples/Request/create_conference.xml") as f:
            createConfEx = f.read()
        with open(path + "/../GeneratedDocExamples/Request/delete_conference.xml") as f:
            deleteConfEx = f.read()
        with open(path + "/../GeneratedDocExamples/Request/update_conference.xml") as f:
            updateConfEx = f.read()
        with open(path + "/../GeneratedDocExamples/Request/retrieve_conference_list.xml") as f:
            retrieveConfListTitleUserEx = f.read()
        with open(path + "/../GeneratedDocExamples/Request/retrieve_conference_user_himself.xml") as f:
            retrieveConfUserHimselfEx = f.read()
        with open(path + "/../GeneratedDocExamples/Request/retrieve_conference_user_other.xml") as f:
            retrieveConfUserOtherEx = f.read()
        with open(path + "/../GeneratedDocExamples/Request/create_conference_user.xml") as f:
            createConfUserEx = f.read()
        with open(path + "/../GeneratedDocExamples/Request/delete_conference_user.xml") as f:
            removeConfUserEx = f.read()
        with open(path + "/../GeneratedDocExamples/Request/update_conference_user.xml") as f:
            updateConfUserEx = f.read()
        with open(path + "/../GeneratedDocExamples/Request/retrieve_conference_user_list.xml") as f:
            retrieveConfUserListEx = f.read()
        with open(path + "/../GeneratedDocExamples/Request/update_conference_user_list.xml") as f:
            updateConfUserListEx = f.read()

        # Load Response Examples
        with open(path + "/../GeneratedDocExamples/Response/authenticate_failed.xml") as f:
            authFailedEx = f.read()
        with open(path + "/../GeneratedDocExamples/Response/internal_server_error.xml") as f:
            intServerErrEx = f.read()
        with open(path + "/../GeneratedDocExamples/Response/forbidden.xml") as f:
            forbiddenEx = f.read()
        with open(path + "/../GeneratedDocExamples/Response/not_implemented.xml") as f:
            notImplementedEx = f.read()
        with open(path + "/../GeneratedDocExamples/Response/not_found.xml") as f:
            notFoundEx = f.read()
        with open(path + "/../GeneratedDocExamples/Response/not_allowed.xml") as f:
            notAllowedEx = f.read()
        with open(path + "/../GeneratedDocExamples/Response/validation_error.xml") as f:
            validationErrEx = f.read()
        with open(path + "/../GeneratedDocExamples/Response/retrieve_conference.xml") as f:
            retrieveConfSucEx = f.read()
        with open(path + "/../GeneratedDocExamples/Response/create_conference.xml") as f:
            createConfSucEx = f.read()
        with open(path + "/../GeneratedDocExamples/Response/delete_conference.xml") as f:
            deleteConfSucEx = f.read()
        with open(path + "/../GeneratedDocExamples/Response/update_conference.xml") as f:
            updateConfSucEx = f.read()
        with open(path + "/../GeneratedDocExamples/Response/retrieve_conference_list.xml") as f:
            retrieveConfListTitleUserSucEx = f.read()
        with open(path + "/../GeneratedDocExamples/Response/retrieve_conference_user.xml") as f:
            retrieveConfUserSucEx = f.read()
        with open(path + "/../GeneratedDocExamples/Response/create_conference_user.xml") as f:
            createConfUserSucEx = f.read()
        with open(path + "/../GeneratedDocExamples/Response/delete_conference_user.xml") as f:
            removeConfUserSucEx = f.read()
        with open(path + "/../GeneratedDocExamples/Response/update_conference_user.xml") as f:
            updateConfUserSucEx = f.read()
        with open(path + "/../GeneratedDocExamples/Response/retrieve_conference_user_list.xml") as f:
            retrieveConfUserListSucEx = f.read()
        with open(path + "/../GeneratedDocExamples/Response/update_conference_user_list.xml") as f:
            updateConfUserListSucEx = f.read()

        # Unique road for an ccmp xml request
        @router.post(
            "/",
            tags=["Global"],
            response_class=CCMPResponseType,
            openapi_extra={
                "requestBody": {
                    "content": {
                        "application/ccmp+xml": {
                            "schema": {
                                "type": "object",
                                "format": "xml",
                                "xml": {"name": "ccmpRequest"},
                            },
                            "examples": {
                                "Get conference information": {
                                    "summary": "Get conference information",
                                    "value": retrieveConfEx,
                                    "description": f"Retrieve the information about a conference.\n"
                                    "- confObjID: The xcon id of the conference to retrieve\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}",
                                },
                                "Create a conference": {
                                    "summary": "Create a conference",
                                    "value": createConfEx,
                                    "description": f"Create a conference.\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}\n"
                                    "- ccmp:confRequest\n"
                                    "\t- confInfo\n"
                                    "\t\t- entity: an xcon auto generate id (see RFC6503 Section 4.3)\n"
                                    "\t\t- info:conference-description\n"
                                    "\t\t\t- info:subject: The title of the conference\n"
                                    "\t\t\t- info:free-text: (Optional) A description of the conference\n"
                                    "\t\t\t- xcon:conference-time: Schedule of the conference, described with an icalendar object (only used for the schedule). It should have only one entry with DTSTART, and DTEND or DURATION\n"
                                    "\t\t- info:users\n"
                                    "\t\t\t- xcon:allowed-users-list: List of participants (the organizer could not be a participant), referenced by there xcon user id (replace 'sip:' in the sip address by 'xcon-userid:')\n"
                                    "\t\t\t- info:user: The information about a user (participant and/or organizer)\n"
                                    "\t\t\t\t- entity: The xcon user id of the user (replace 'sip:' in the sip address by 'xcon-userid:')\n"
                                    "\t\t\t\t- roles: List of roles for each participant. Possible role:\n"
                                    "\t\t\t\t\t- participant: Participant of the conference (the organizer could not be a participant)\n"
                                    "\t\t\t\t\t- organizer: Organizer of the conference (it should be the same as the one that send the request)\n",
                                },
                                "Delete a conference": {
                                    "summary": "Delete a conference",
                                    "value": deleteConfEx,
                                    "description": "Delete an existing conference.\n"
                                    f"- confObjID: The xcon id of the conference to delete\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}",
                                },
                                "Update a conference": {
                                    "summary": "Update a conference",
                                    "value": updateConfEx,
                                    "description": "Update the information about an existing conference.\n"
                                    "- confObjID: The xcon id of the conference to update\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}\n"
                                    "- ccmp:confRequest\n"
                                    "\t- confInfo: Possible fields are the same than ones to create a conference, except entity that should have the same value that confObjID\n"
                                    "\t\t- To update the value of a field, include if to the request\n"
                                    "\t\t- To delete the value of a field, include it to the request with an empty value\n"
                                    "\t\t- To not update a field, do not include it in the request\n"
                                    "\t\t- users: If want to update users, you should include all new users information at the same time",
                                },
                                "Update a conference users list": {
                                    "summary": "Update a conference users list",
                                    "value": updateConfUserListEx,
                                    "description": "Update the users list of an existing conference.\n"
                                    "- confObjID: The xcon id of the conference to update\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}\n"
                                    "- ccmp:usersRequest\n"
                                    "\t- info:usersInfo: Same fields than the ones of 'info:users' from \"Create a conference\" example. The new provided list of users will replace the old one",
                                },
                                "Get list of conference IDs": {
                                    "summary": "Get list of conference IDs",
                                    "value": retrieveConfListTitleUserEx,
                                    "description": "Retrieve the IDs list of the conference where you are the organizer or a participant. This list could be filtered.\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}\n"
                                    "- ccmp:confsRequest\n"
                                    "\t- xpathFilter: (Optional) A xpath filter to filter the conference. Possible operations:\n"
                                    "\t\t- //conference-info[info:users/user/@entity='xcon-userid:test_ccmp_alice@sip.linphone.org']: The conference should have the user referenced by its xcon user ID\n"
                                    "\t\t- //conference-info[contains(info:conference-description/info:subject,'second test')]: The conference should have the text included in its title\n"
                                    "\t\t- //conference-info[contains(info:conference-description/info:subject,'second test') and info:users/user/@entity='xcon-userid:test_ccmp_alice@sip.linphone.org']: Combination of both operation (used as an AND operation)\n",
                                },
                                "Get it's own user information in a conference": {
                                    "summary": "Get it's own user information in a conference",
                                    "value": retrieveConfUserHimselfEx,
                                    "description": "Retrieve its own user information in a conference.\n"
                                    "- confObjID: The xcon id of the conference to find the user information\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}",
                                },
                                "Get other user information in a conference": {
                                    "summary": "Get other user information in a conference",
                                    "value": retrieveConfUserOtherEx,
                                    "description": "Retrieve the user information of another user in a conference.\n"
                                    "- confObjID: The xcon id of the conference to find the user information\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}\n"
                                    "- ccmp:userRequest\n"
                                    "\t- userInfo\n"
                                    "\t\t- entity: The xcon user id of the user to search (replace 'sip:' in the sip address by 'xcon-userid:')",
                                },
                                "Add a user in a conference": {
                                    "summary": "Add a user in a conference",
                                    "value": createConfUserEx,
                                    "description": "Add a user in a conference.\n"
                                    f"- confObjID: The xcon id of the conference where add a new user\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}"
                                    "- ccmp:userRequest\n"
                                    "\t- userInfo: User info of the user to add. Same fields that the one used for 'info:user' in \"Create a conference\" example",
                                },
                                "Remove a user from a conference": {
                                    "summary": "Remove a user from a conference",
                                    "value": removeConfUserEx,
                                    "description": "Remove a user from a conference.\n"
                                    f"- confObjID: The xcon id of the conference where remove a user\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}"
                                    "- ccmp:userRequest\n"
                                    "\t- userInfo:\n"
                                    "\t\t- entity: The xcon user id of the user to remove (replace 'sip:' in the sip address by 'xcon-userid:')",
                                },
                                "Update user information in a conference": {
                                    "summary": "Update user information in a conference",
                                    "value": updateConfUserEx,
                                    "description": "Update the user information in a conference.\n"
                                    f"- confObjID: The xcon id of the conference where update a user\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}"
                                    "- ccmp:userRequest\n"
                                    "\t- userInfo: User info of the user to update. Same fields that the one used for 'info:user' in \"Create a conference\" example. It could be yourself or another user",
                                },
                                "Get the users list from a conference": {
                                    "summary": "Get the users list from a conference",
                                    "value": retrieveConfUserListEx,
                                    "description": f"Retrieve the users list of a conference.\n"
                                    "- confObjID: The xcon id of the conference to retrieve the list of users\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}",
                                },
                            },
                        }
                    }
                }
            },
            responses={
                401: {
                    "description": "Authenticate failed",
                    "content": {
                        "application/ccmp+xml": {
                            "example": authFailedEx,
                            "schema": {
                                "type": "object",
                                "format": "xml",
                                "xml": {"name": "ccmpResponse", "prefix": "ccmp"},
                            },
                        }
                    },
                },
                403: {
                    "description": "Forbidden",
                    "content": {
                        "application/ccmp+xml": {
                            "example": forbiddenEx,
                            "schema": {
                                "type": "object",
                                "format": "xml",
                                "xml": {"name": "ccmpResponse", "prefix": "ccmp"},
                            },
                        }
                    },
                },
                404: {
                    "description": "Not found",
                    "content": {
                        "application/ccmp+xml": {
                            "example": notFoundEx,
                            "schema": {
                                "type": "object",
                                "format": "xml",
                                "xml": {"name": "ccmpResponse", "prefix": "ccmp"},
                            },
                        }
                    },
                },
                422: {
                    "description": "Validation Error",
                    "content": {
                        "application/ccmp+xml": {
                            "example": validationErrEx,
                            "schema": {
                                "type": "object",
                                "format": "xml",
                                "xml": {"name": "ccmpResponse", "prefix": "ccmp"},
                            },
                        }
                    },
                },
                426: {
                    "description": "Not allowed",
                    "content": {
                        "application/ccmp+xml": {
                            "example": notAllowedEx,
                            "schema": {
                                "type": "object",
                                "format": "xml",
                                "xml": {"name": "ccmpResponse", "prefix": "ccmp"},
                            },
                        }
                    },
                },
                500: {
                    "description": "Internal server error",
                    "content": {
                        "application/ccmp+xml": {
                            "example": intServerErrEx,
                            "schema": {
                                "type": "object",
                                "format": "xml",
                                "xml": {"name": "ccmpResponse", "prefix": "ccmp"},
                            },
                        }
                    },
                },
                501: {
                    "description": "Not implemented",
                    "content": {
                        "application/ccmp+xml": {
                            "example": notImplementedEx,
                            "schema": {
                                "type": "object",
                                "format": "xml",
                                "xml": {"name": "ccmpResponse", "prefix": "ccmp"},
                            },
                        }
                    },
                },
                200: {
                    "Description": "Success",
                    "content": {
                        "application/ccmp+xml": {
                            "examples": {
                                "Get conference information": {
                                    "summary": "Get conference information",
                                    "value": retrieveConfSucEx,
                                    "description": 'Response for a "Get conference information" request.\n'
                                    "- confObjID: The xcon id of the conference to retrieve\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}\n"
                                    f"{self.CONF_VERSION_DOC_DESCRIPTION}\n"
                                    "- ccmp:confResponse\n"
                                    "\t- confInfo\n"
                                    "\t\t- entity : the xcon id of the conference\n"
                                    "\t\t- info:conference-description\n"
                                    "\t\t\t- info:subject: The title of the conference\n"
                                    "\t\t\t- info:free-text: (Optional) A description of the conference\n"
                                    "\t\t\t- info:conf-uris: URIs of the conference. Contain one entry form the SIP URI and if URI handler server is set in config a second entry with the url link\n"
                                    "\t\t\t- xcon:conference-time: Schedule of the conference, described with an icalendar object (only used for the schedule). Have only one entry\n"
                                    "\t\t- info:users\n"
                                    "\t\t\t- xcon:allowed-users-list: List of participants (this organizer could not be a participant), referenced by there xcon user id (replace 'sip:' in the sip address by 'xcon-userid:')\n"
                                    "\t\t\t- info:user: The information about a user (participant and/or organizer)\n"
                                    "\t\t\t\t- entity: The xcon user id of the user (replace 'sip:' in the sip address by 'xcon-userid:')\n"
                                    "\t\t\t\t- roles: List of roles for each participant. Possible role:\n"
                                    "\t\t\t\t\t- participant: Participant of the conference\n"
                                    "\t\t\t\t\t- organizer: Organizer of the conference\n"
                                    "\t\t\t\t- associated-aors: List of associated URI for each participant. Should contain one entry with teh SIP URI:\n",
                                },
                                "Create a conference": {
                                    "summary": "Create a conference",
                                    "value": createConfSucEx,
                                    "description": 'Response for a "Create a conference" request.\n'
                                    "- confObjID: The xcon id of the created conference\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}\n"
                                    f"{self.CONF_VERSION_DOC_DESCRIPTION}",
                                },
                                "Delete a conference": {
                                    "summary": "Delete a conference",
                                    "value": deleteConfSucEx,
                                    "description": 'Response for a "Delete a conference" request.\n'
                                    "- confObjID: The xcon id of the deleted conference\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}",
                                },
                                "Update a conference": {
                                    "summary": "Update a conference",
                                    "value": updateConfSucEx,
                                    "description": 'Response for an "Update a conference" request.\n'
                                    "- confObjID: The xcon id of the updated conference\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}\n"
                                    f"{self.CONF_VERSION_DOC_DESCRIPTION}\n"
                                    "- ccmp:confResponse:\n"
                                    '\t- confInfo: All information about the updated conference. Contain the same fields that the "Get conference information" response',
                                },
                                "Update a conference users list": {
                                    "summary": "Update a conference users list",
                                    "value": updateConfUserListSucEx,
                                    "description": 'Response for an "Update a conference users list" request.\n'
                                    "- confObjID: The xcon id of the updated conference\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}\n"
                                    f"{self.CONF_VERSION_DOC_DESCRIPTION}",
                                },
                                "Get list of conference IDs": {
                                    "summary": "Get list of conference IDs",
                                    "value": retrieveConfListTitleUserSucEx,
                                    "description": 'Response for a "Get list of conference IDs" request.\n'
                                    "- confObjID: The xcon id of the conference\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}\n"
                                    "- ccmp:confsResponse: One entry for each conference\n"
                                    "\t- info:confsInfo"
                                    "\t\t- info:entry\n"
                                    "\t\t\t- info:uri: The xcon obj id of the conference\n",
                                },
                                "Get user information in a conference": {
                                    "summary": "Get user information in a conference",
                                    "value": retrieveConfUserSucEx,
                                    "description": 'Response for a "Get conference user information in a conference" request.\n'
                                    "- confObjID: The xcon id of the conference\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}\n"
                                    f"{self.CONF_VERSION_DOC_DESCRIPTION}\n"
                                    "- ccmp:userResponse:\n"
                                    "\t- info:user: Same information that 'info:user' field of \"Create a conference\" response",
                                },
                                "Add a user in a conference": {
                                    "summary": "Add a user in a conference",
                                    "value": createConfUserSucEx,
                                    "description": 'Response for an "Add a user in a conference" request.\n'
                                    "- confObjID: The xcon id of the updated conference\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}\n"
                                    f"{self.CONF_VERSION_DOC_DESCRIPTION}",
                                },
                                "Remove a user from a conference": {
                                    "summary": "Remove a user from a conference",
                                    "value": removeConfUserSucEx,
                                    "description": 'Response for a "Remove a user from a conference" request.\n'
                                    "- confObjID: The xcon id of the updated conference\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}\n"
                                    f"{self.CONF_VERSION_DOC_DESCRIPTION}",
                                },
                                "Update user information in a conference": {
                                    "summary": "Update user information in a conference",
                                    "value": updateConfUserSucEx,
                                    "description": 'Response for an "Update user information in a conference" request.\n'
                                    "- confObjID: The xcon id of the updated conference\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}\n"
                                    f"{self.CONF_VERSION_DOC_DESCRIPTION}",
                                },
                                "Get the users list from a conference": {
                                    "summary": "Get the users list from a conference",
                                    "value": retrieveConfUserListSucEx,
                                    "description": 'Response for a "Get the users list from a conference" request.\n'
                                    "- confObjID: The xcon id of the updated conference\n"
                                    f"{self.CONF_USER_ID_DOC_DESCRIPTION}\n"
                                    f"{self.CONF_VERSION_DOC_DESCRIPTION}\n"
                                    "- ccmp:usersResponse:\n"
                                    "\t- info:users: Same information that 'info:users' field of \"Create a conference\" response",
                                },
                            },
                            "schema": {
                                "type": "object",
                                "format": "xml",
                                "xml": {"name": "ccmpResponse", "prefix": "ccmp"},
                            },
                        }
                    },
                },
            },
        )
        async def all_ccmp_request(
            request: Request,
            token: Annotated[
                Union[dict[Any, Any], None],
                Depends(
                    self._authenticatePayloadChecker.get_authenticate_payload(True)
                    if self._authenticatePayloadChecker
                    else lambda: None
                ),
            ],
        ):
            logger.info(f"CCMP request from '{request.client}' to '{request.url}'")
            ccmpRequest: Union[CCMPRequest, None] = None
            try:
                # --- Get body content
                body = await request.body()
                logger.info(f"Request body : {body}")
                body = re.sub(r"<\?xml.*\?>", "", body.decode("utf-8"))

                try:
                    ccmpRequestXML = LET.fromstring(body)
                except Exception as e:
                    logger.warning(f"The request body could not be converted to an lxml.etree element, {e}")
                    raise HTTPCCMPException(
                        detail="Could not convert request body to a valid xml element", status_code=422
                    )

                # --- Check request with XSD Schema
                xmlChecker = XMLChecker()
                checkXMLRequest = xmlChecker.check_xml_etree(ccmpRequestXML)
                if not checkXMLRequest[0]:
                    logger.warning(f"XML does not satisfy the the XSD schema. Errors : {checkXMLRequest[1]}")
                    raise HTTPCCMPException(
                        detail=f"XML in the body request is not a validate CCMP (cf RFC6503):\n {checkXMLRequest[1]}",
                        status_code=400,
                    )

                # --- Process the request and get the response
                ccmpRequest = getCCMPRequestFromXML(ccmpRequestXML, config)

                # --- Check the sip identity of the token with the confUserID
                if config.flexisipCCMP.enable_authentication and config.keycloak:
                    if token is None:
                        logger.warning(
                            "Could not check token sip identity with confUserID : Authentication is activated but token is None"
                        )
                        raise HTTPCCMPException(
                            detail="Internal error while checking authentication",
                            status_code=500,
                        )
                    token_userID = fieldsUtils.createXCONUserIDFromSIPUserURI(
                        str(token.get(config.keycloak.sip_id_clim))
                    )
                    if ccmpRequest.confUserId and ccmpRequest.confUserId != token_userID:
                        logger.warning(
                            f"token {config.keycloak.sip_id_clim} '{token_userID}' does not match with the xcon confUserID '{ccmpRequest.confUserId}'"
                        )
                        raise HTTPCCMPException(
                            detail=f"token {config.keycloak.sip_id_clim} '{token_userID}' does not match with the xcon confUserID '{ccmpRequest.confUserId}'",
                            status_code=400,
                        )

                coreManager = self._sdkManager.getCoreManager("coreManager")
                response: CCMPResponse = await processCCMPRequest(ccmpRequest, coreManager, config)
                logger.info("Generate XML Response")
                ccmpResponseXML = getXMLFromCCMPResponse(response, config)

                # --- Check response with XSD Schema
                checkXMLResponse = xmlChecker.check_xml_etree(ccmpRequestXML)
                if not checkXMLResponse[0]:
                    logger.warning(
                        f"The XML response generated does not satisfy the XSD schema. Errors: {checkXMLResponse[1]}"
                    )
                    raise HTTPCCMPException(
                        detail=f"XML response generated is not a validate CCMP",
                        status_code=500,
                    )

                # --- Encode the XML into a string and return the response
                f = BytesIO()
                et = LET.ElementTree(ccmpResponseXML)
                et.write(f, encoding="utf-8", xml_declaration=True, pretty_print=True)
                returnBody = f.getvalue().decode()
                logger.info(f"Respond with a {response.responseCode} status. Body : {returnBody}")
                return Response(content=returnBody, status_code=response.responseCode)
            except HTTPCCMPException as e:
                raise e
            except Exception as e:
                confUserId = (
                    ccmpRequest.confUserId if ccmpRequest is not None and ccmpRequest.confUserId is not None else ""
                )
                operation = (
                    ccmpRequest.operation if ccmpRequest is not None and ccmpRequest.operation is not None else None
                )
                confObjId = (
                    ccmpRequest.confObjId if ccmpRequest is not None and ccmpRequest.confObjId is not None else None
                )
                status_code = e.status_code if isinstance(e, HTTPException) else 500
                detail = e.detail if isinstance(e, HTTPException) else "Internal Server Error"
                ccmpResponse = CCMPResponse(
                    confUserID=confUserId,
                    responseCode=status_code,
                    typeOfRequest=None,
                    responseString=detail,
                    operation=operation,
                    confObjID=confObjId,
                )
                raise HTTPCCMPException(status_code, ccmpResponse)
