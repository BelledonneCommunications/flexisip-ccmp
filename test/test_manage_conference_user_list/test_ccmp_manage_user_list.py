# Copyright (C) 2010-2024 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import os
from fastapi.testclient import TestClient
from flexisipccmp.main import app
from test.utils import (
    compareTwoXMLStr,
    getFileContentAsString,
    getValidToken,
)


path = os.path.dirname(os.path.abspath(__file__))

VALID_TOKEN = getValidToken()

VALID_HEADER = {
    "Authorization": f"Bearer {VALID_TOKEN}",
    "Content-type": "application/ccmp+xml",
}

# --- File Path
# XML Request
PATH_CCMP_REQUEST_NO_OPERATION_CONFERENCE_USER_LIST = "/test_files/ccmp/request/no_operation_conference_user_list.xml"
PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_LIST = "/test_files/ccmp/request/create_conference_user_list.xml"
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_LIST = "/test_files/ccmp/request/delete_conference_user_list.xml"
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_LIST = "/test_files/ccmp/request/retrieve_conference_user_list.xml"
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_LIST_NOT_ALLOWED = (
    "/test_files/ccmp/request/retrieve_conference_user_list_not_allowed.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_LIST_CONFERENCE_IN_PAST = (
    "/test_files/ccmp/request/retrieve_conference_user_list_conference_in_past.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_LIST_WITH_USERSINFO = (
    "/test_files/ccmp/request/retrieve_conference_user_list_with_usersinfo.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_LIST_NO_CONFID = (
    "/test_files/ccmp/request/retrieve_conference_user_list_no_confid.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_LIST_NO_USERID = (
    "/test_files/ccmp/request/retrieve_conference_user_list_no_userid.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_LIST_NOT_EXIST = (
    "/test_files/ccmp/request/retrieve_conference_user_list_not_exist.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_LIST = "/test_files/ccmp/request/update_conference_user_list.xml"
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_LIST_NOT_ALLOWED = (
    "/test_files/ccmp/request/update_conference_user_list_not_allowed.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_LIST_NO_CONFID = (
    "/test_files/ccmp/request/update_conference_user_list_no_confid.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_LIST_NO_USERID = (
    "/test_files/ccmp/request/update_conference_user_list_no_userid.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_LIST_NO_USERINFO = (
    "/test_files/ccmp/request/update_conference_user_list_no_userinfo.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_LIST_NOT_EXIST = (
    "/test_files/ccmp/request/update_conference_user_list_not_exist.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_LIST_USERINFO_INVALID = (
    "/test_files/ccmp/request/update_conference_user_list_userinfo_invalid.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_LIST_CONFERENCE_IN_PAST = (
    "/test_files/ccmp/request/update_conference_user_list_conference_in_past.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_LIST_NO_PARTICIPANT = (
    "/test_files/ccmp/request/update_conference_user_list_no_participant.xml"
)

# XML Response
PATH_CCMP_RESPONSE_NO_OPERATION_CONFERENCE_USER_LIST = (
    "/test_files/ccmp/response/error_no_operation_conference_user_list.xml"
)
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_LIST = "/test_files/ccmp/response/error_create_conference_user_list.xml"
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_LIST = "/test_files/ccmp/response/error_delete_conference_user_list.xml"
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_LIST = "/test_files/ccmp/response/success_retrieve_conference_user_list.xml"
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_LIST_NOT_ALLOWED = (
    "/test_files/ccmp/response/error_retrieve_conference_user_list_not_allowed.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_LIST_CONFERENCE_IN_PAST = (
    "/test_files/ccmp/response/success_retrieve_conference_user_list_conference_in_past.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_LIST_WITH_USERSINFO = (
    "/test_files/ccmp/response/error_retrieve_conference_user_list_with_usersinfo.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_LIST_NO_CONFID = (
    "/test_files/ccmp/response/error_retrieve_conference_user_list_no_confid.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_LIST_NO_USERID = (
    "/test_files/ccmp/response/error_retrieve_conference_user_list_no_userid.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_LIST_NOT_EXIST = (
    "/test_files/ccmp/response/error_retrieve_conference_user_list_not_exist.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_LIST = "/test_files/ccmp/response/success_update_conference_user_list.xml"
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_LIST_NOT_ALLOWED = (
    "/test_files/ccmp/response/error_update_conference_user_list_not_allowed.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_LIST_NO_CONFID = (
    "/test_files/ccmp/response/error_update_conference_user_list_no_confid.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_LIST_NO_USERID = (
    "/test_files/ccmp/response/error_update_conference_user_list_no_userid.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_LIST_NO_USERINFO = (
    "/test_files/ccmp/response/error_update_conference_user_list_no_userinfo.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_LIST_NOT_EXIST = (
    "/test_files/ccmp/response/error_update_conference_user_list_not_exist.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_LIST_USERINFO_INVALID = (
    "/test_files/ccmp/response/error_update_conference_user_list_userinfo_invalid.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_LIST_CONFERENCE_IN_PAST = (
    "/test_files/ccmp/response/success_update_conference_user_list_conference_in_past.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_LIST_NO_PARTICIPANT = (
    "/test_files/ccmp/response/error_update_conference_user_list_no_participant.xml"
)

# --------------------------
# -- UNALLOWED OPERATION ---
# --------------------------


def test_CCMP_no_operation_user_list():
    """CCMP: users request without operation"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_NO_OPERATION_CONFERENCE_USER_LIST)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_NO_OPERATION_CONFERENCE_USER_LIST)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_create_user_list():
    """CCMP: users request with the unexpected create operation"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_LIST)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_LIST)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 403


def test_CCMP_delete_user_list():
    """CCMP: users request with the unexpected delete operation"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_LIST)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_LIST)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 403


# --------------------------
# --- RETRIEVE OPERATION ---
# --------------------------


def test_CCMP_retrieve_user_list():
    """CCMP: Retrieve the user list of a conference"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_LIST)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_LIST)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 200


def test_CCMP_retrieve_user_list_with_usersinfo():
    """CCMP: Retrieve the user list of a conference with unexpected usersInfo argument"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_LIST_WITH_USERSINFO)
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_LIST_WITH_USERSINFO
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_retrieve_user_list_not_allowed():
    """CCMP: Retrieve the user list of a conference but asker is not allowed"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_LIST_NOT_ALLOWED)
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_LIST_NOT_ALLOWED
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 426


def test_CCMP_retrieve_user_list_no_confid():
    """CCMP: Retrieve the user list of a conference but confobjid is missing"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_LIST_NO_CONFID)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_LIST_NO_CONFID)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_retrieve_user_list_no_userid():
    """CCMP: Retrieve the user list of a conference but userid is missing"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_LIST_NO_USERID)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_LIST_NO_USERID)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_retrieve_user_list_not_exist():
    """CCMP: Retrieve the user list of a conference but conference does not exist"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_LIST_NOT_EXIST)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_LIST_NOT_EXIST)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 404


def test_CCMP_retrieve_user_list_in_past():
    """CCMP: Retrieve the user list of a conference in the past"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_LIST_CONFERENCE_IN_PAST)
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_LIST_CONFERENCE_IN_PAST
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 200


# --------------------------
# ---- UPDATE OPERATION ----
# --------------------------


def test_CCMP_update_user_list_without_usersInfo():
    """CCMP: Update the user list of a conference but usersInfo is missing"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_LIST_NO_USERINFO)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_LIST_NO_USERINFO)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_update_user_list():
    """CCMP: Update the user list of a conference"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_LIST)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_LIST)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 200


def test_CCMP_update_user_list_usersInfo_invalid():
    """CCMP: Update the user list of a conference but usersInfo is invalid"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_LIST_USERINFO_INVALID)
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_LIST_USERINFO_INVALID
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_update_user_list_not_allowed():
    """CCMP: Update the user list of a conference but asker is not allowed"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_LIST_NOT_ALLOWED)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_LIST_NOT_ALLOWED)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 426


def test_CCMP_update_user_list_no_confid():
    """CCMP: Update the user list of a conference but confid is missing"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_LIST_NO_CONFID)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_LIST_NO_CONFID)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_update_user_list_no_userid():
    """CCMP: Update the user list of a conference but userid is missing"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_LIST_NO_USERID)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_LIST_NO_USERID)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_update_user_list_not_exist():
    """CCMP: Update the user list of a conference but conference does not exist"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_LIST_NOT_EXIST)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_LIST_NOT_EXIST)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 404


def test_CCMP_update_user_list_conference_in_past():
    """CCMP: Update the user list on a past conference"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_LIST_CONFERENCE_IN_PAST)
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_LIST_CONFERENCE_IN_PAST
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 200


def test_CCMP_update_user_list_no_participant():
    """CCMP: Update the user list on a conference with no participant"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_LIST_NO_PARTICIPANT)
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_LIST_NO_PARTICIPANT
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400
