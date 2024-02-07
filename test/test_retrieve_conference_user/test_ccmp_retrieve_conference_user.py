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
PATH_CCMP_REQUEST_NO_OPERATION_CONFERENCE_USER = "/test_files/ccmp/request/no_operation_conference_user.xml"
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_HIMSELF = "/test_files/ccmp/request/retrieve_conference_user_himself.xml"
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_HIMSELF_WITH_USERINFO = (
    "/test_files/ccmp/request/retrieve_conference_user_himself_with_userinfo.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_HIMSELF_NOT_IN_CONFERENCE = (
    "/test_files/ccmp/request/retrieve_conference_user_himself_not_in_conference.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_HIMSELF_CONFERENCE_NOT_EXIST = (
    "/test_files/ccmp/request/retrieve_conference_user_himself_conference_not_exist.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_HIMSELF_CONFERENCE_IN_PAST = (
    "/test_files/ccmp/request/retrieve_conference_user_himself_conference_in_past.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_OTHER = "/test_files/ccmp/request/retrieve_conference_user_other.xml"
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_OTHER_NOT_IN_CONFERENCE = (
    "/test_files/ccmp/request/retrieve_conference_user_other_not_in_conference.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_OTHER_USER_NOT_EXIST = (
    "/test_files/ccmp/request/retrieve_conference_user_other_user_not_exist.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_OTHER_CONFERENCE_NOT_EXIST = (
    "/test_files/ccmp/request/retrieve_conference_user_other_conference_not_exist.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_OTHER_NOT_ALLOWED = (
    "/test_files/ccmp/request/retrieve_conference_user_other_not_allowed.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_OTHER_CONFERENCE_IN_PAST = (
    "/test_files/ccmp/request/retrieve_conference_user_other_conference_in_past.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_NO_CONFID = "/test_files/ccmp/request/retrieve_conference_user_no_confid.xml"
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_NO_USERID = "/test_files/ccmp/request/retrieve_conference_user_no_userid.xml"
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_MULTIPLE_USERINFO = (
    "/test_files/ccmp/request/retrieve_conference_user_multiple_userinfo.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_USERINFO_INVALID = (
    "/test_files/ccmp/request/retrieve_conference_user_userinfo_invalid.xml"
)

# XML Response
PATH_CCMP_RESPONSE_NO_OPERATION_CONFERENCE_USER = "/test_files/ccmp/response/error_no_operation_conference_user.xml"
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_HIMSELF = (
    "/test_files/ccmp/response/success_retrieve_conference_user_himself.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_HIMSELF_WITH_USERINFO = (
    "/test_files/ccmp/response/error_retrieve_conference_user_himself_with_userinfo.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_HIMSELF_NOT_IN_CONFERENCE = (
    "/test_files/ccmp/response/error_retrieve_conference_user_himself_not_in_conference.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_HIMSELF_CONFERENCE_NOT_EXIST = (
    "/test_files/ccmp/response/error_retrieve_conference_user_himself_conference_not_exist.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_HIMSELF_CONFERENCE_IN_PAST = (
    "/test_files/ccmp/response/success_retrieve_conference_user_himself_conference_in_past.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_OTHER = (
    "/test_files/ccmp/response/success_retrieve_conference_user_other.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_OTHER_NOT_IN_CONFERENCE = (
    "/test_files/ccmp/response/error_retrieve_conference_user_other_not_in_conference.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_OTHER_USER_NOT_EXIST = (
    "/test_files/ccmp/response/error_retrieve_conference_user_other_user_not_exist.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_OTHER_CONFERENCE_NOT_EXIST = (
    "/test_files/ccmp/response/error_retrieve_conference_user_other_conference_not_exist.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_OTHER_NOT_ALLOWED = (
    "/test_files/ccmp/response/error_retrieve_conference_user_other_not_allowed.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_OTHER_CONFERENCE_IN_PAST = (
    "/test_files/ccmp/response/success_retrieve_conference_user_other_conference_in_past.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_NO_CONFID = (
    "/test_files/ccmp/response/error_retrieve_conference_user_no_confid.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_NO_USERID = (
    "/test_files/ccmp/response/error_retrieve_conference_user_no_userid.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_MULTIPLE_USERINFO = (
    "/test_files/ccmp/response/error_retrieve_conference_user_multiple_userinfo.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_USERINFO_INVALID = (
    "/test_files/ccmp/response/error_retrieve_conference_user_userinfo_invalid.xml"
)

# TODO : Add case asker is normal / administrator / creator and asked new is normal/administrator
# TODO : Add case asker not in conference


# --------------------------
# -- UNALLOWED OPERATION ---
# --------------------------


def test_CCMP_no_operation_user():
    """CCMP: user request without operation"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_NO_OPERATION_CONFERENCE_USER)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_NO_OPERATION_CONFERENCE_USER)
        # Test the create request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


# --------------------------
# --- RETRIEVE OPERATION ---
# --------------------------


# --- Himself


def test_CCMP_retrieve_user_himself():
    """CCMP: Retrieve user information about himself"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_HIMSELF)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_HIMSELF)
        # Test the retrieve request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 200


def test_CCMP_retrieve_user_himself_with_userinfo():
    """CCMP: Retrieve user information about himself but include unexpected userInfo"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(
            path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_HIMSELF_WITH_USERINFO
        )
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_HIMSELF_WITH_USERINFO
        )
        # Test the retrieve request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_retrieve_user_himself_not_in_conference():
    """CCMP: Retrieve user information about himself but user is not in the conference"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(
            path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_HIMSELF_NOT_IN_CONFERENCE
        )
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_HIMSELF_NOT_IN_CONFERENCE
        )
        # Test the retrieve request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 426


def test_CCMP_retrieve_user_himself_conference_not_exist():
    """CCMP: Retrieve user information about himself but conference does not exist"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(
            path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_HIMSELF_CONFERENCE_NOT_EXIST
        )
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_HIMSELF_CONFERENCE_NOT_EXIST
        )
        # Test the retrieve request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 404


def test_CCMP_retrieve_user_himself_conference_in_past():
    """CCMP: Retrieve user information about himself in a past conference"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(
            path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_HIMSELF_CONFERENCE_IN_PAST
        )
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_HIMSELF_CONFERENCE_IN_PAST
        )
        # Test the retrieve request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 200


# --- Other


def test_CCMP_retrieve_other_user():
    """CCMP: Retrieve user information about another user"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_OTHER)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_OTHER)
        # Test the retrieve request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 200


def test_CCMP_retrieve_other_user_not_in_conference():
    """CCMP: Retrieve user information about another user but user is not in the conference"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(
            path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_OTHER_NOT_IN_CONFERENCE
        )
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_OTHER_NOT_IN_CONFERENCE
        )
        # Test the retrieve request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 404


def test_CCMP_retrieve_other_user_not_exist():
    """CCMP: Retrieve user information about another user but user does not exist"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(
            path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_OTHER_USER_NOT_EXIST
        )
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_OTHER_USER_NOT_EXIST
        )
        # Test the retrieve request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 404


def test_CCMP_retrieve_user_other_conference_not_exist():
    """CCMP: Retrieve user information of a conference but confobjid does not refer to an existing conference"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(
            path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_OTHER_CONFERENCE_NOT_EXIST
        )
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_OTHER_CONFERENCE_NOT_EXIST
        )
        # Test the retrieve request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 404


def test_CCMP_retrieve_user_other_not_allowed():
    """CCMP: Retireve user information about another user but asker not allowed"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_OTHER_NOT_ALLOWED)
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_OTHER_NOT_ALLOWED
        )
        # Test the retrieve request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 426


def test_CCMP_retrieve_user_other_conference_in_past():
    """CCMP: Retrieve user information about another user in a past conference"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(
            path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_OTHER_CONFERENCE_IN_PAST
        )
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_OTHER_CONFERENCE_IN_PAST
        )
        # Test the retrieve request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 200


# --- Global


def test_CCMP_retrieve_user_no_confid():
    """CCMP: Retrieve user information of a conference but confobjid is missing"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_NO_CONFID)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_NO_CONFID)
        # Test the retrieve request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_retrieve_user_no_userid():
    """CCMP: Retrieve user information about himself but userid is missing"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_NO_USERID)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_NO_USERID)
        # Test the retrieve request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_retrieve_user_conference_multiple_userinfo():
    """CCMP: Retrieve user information of a conference provide multiple userinfo"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_MULTIPLE_USERINFO)
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_MULTIPLE_USERINFO
        )
        # Test the retrieve request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_retrieve_user_conference_userinfo_invalid():
    """CCMP: Retrieve user information of a conference with an invalid userinfo"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_USER_USERINFO_INVALID)
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_USER_USERINFO_INVALID
        )
        # Test the retrieve request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400
