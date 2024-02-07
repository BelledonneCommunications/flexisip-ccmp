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
# Common
PATH_CCMP_REQUEST_CREATE_CONFERENCE_OTHER_USER = "/../common/request/create_conference_other_user.xml"
PATH_CCMP_REQUEST_CREATE_CONFERENCE = "/../common/request/create_conference.xml"

# XML Request
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_HIMSELF = "/test_files/ccmp/request/delete_conference_user_himself.xml"
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_HIMSELF_NOT_IN_CONFERENCE = (
    "/test_files/ccmp/request/delete_conference_user_himself_not_in_conference.xml"
)
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_HIMSELF_WITH_USERINFO = (
    "/test_files/ccmp/request/delete_conference_user_himself_with_userinfo.xml"
)
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_HIMSELF_CONFERENCE_NOT_EXIST = (
    "/test_files/ccmp/request/delete_conference_user_himself_conference_not_exist.xml"
)
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_OTHER = "/test_files/ccmp/request/delete_conference_user_other.xml"
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_OTHER_NOT_IN_CONFERENCE = (
    "/test_files/ccmp/request/delete_conference_user_other_not_in_conference.xml"
)
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_OTHER_USER_NOT_EXIST = (
    "/test_files/ccmp/request/delete_conference_user_other_user_not_exist.xml"
)
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_OTHER_CONFERENCE_NOT_EXIST = (
    "/test_files/ccmp/request/delete_conference_user_other_conference_not_exist.xml"
)
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_OTHER_NOT_ALLOWED = (
    "/test_files/ccmp/request/delete_conference_user_other_not_allowed.xml"
)
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_NO_CONFID = "/test_files/ccmp/request/delete_conference_user_no_confid.xml"
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_NO_USERID = "/test_files/ccmp/request/delete_conference_user_no_userid.xml"
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_MULTIPLE_USERINFO = (
    "/test_files/ccmp/request/delete_conference_user_multiple_userinfo.xml"
)
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_USERINFO_INVALID = (
    "/test_files/ccmp/request/delete_conference_user_userinfo_invalid.xml"
)
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_LAST_ONE = (
    "/test_files/ccmp/request/delete_conference_user_last_participant.xml"
)
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_CONFERENCE_IN_PAST = (
    "/test_files/ccmp/request/delete_conference_user_conference_in_past.xml"
)

# XML Response
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_HIMSELF = "/test_files/ccmp/response/error_delete_conference_user_himself.xml"
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_HIMSELF_NOT_IN_CONFERENCE = (
    "/test_files/ccmp/response/error_delete_conference_user_himself_not_in_conference.xml"
)
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_HIMSELF_WITH_USERINFO = (
    "/test_files/ccmp/response/error_delete_conference_user_himself_with_userinfo.xml"
)
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_HIMSELF_CONFERENCE_NOT_EXIST = (
    "/test_files/ccmp/response/error_delete_conference_user_himself_conference_not_exist.xml"
)
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_OTHER = "/test_files/ccmp/response/success_delete_conference_user_other.xml"
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_OTHER_NOT_IN_CONFERENCE = (
    "/test_files/ccmp/response/error_delete_conference_user_other_not_in_conference.xml"
)
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_OTHER_USER_NOT_EXIST = (
    "/test_files/ccmp/response/error_delete_conference_user_other_user_not_exist.xml"
)
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_OTHER_CONFERENCE_NOT_EXIST = (
    "/test_files/ccmp/response/error_delete_conference_user_other_conference_not_exist.xml"
)
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_OTHER_NOT_ALLOWED = (
    "/test_files/ccmp/response/error_delete_conference_user_other_not_allowed.xml"
)
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_NO_CONFID = (
    "/test_files/ccmp/response/error_delete_conference_user_no_confid.xml"
)
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_NO_USERID = (
    "/test_files/ccmp/response/error_delete_conference_user_no_userid.xml"
)
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_MULTIPLE_USERINFO = (
    "/test_files/ccmp/response/error_delete_conference_user_multiple_userinfo.xml"
)
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_USERINFO_INVALID = (
    "/test_files/ccmp/response/error_delete_conference_user_userinfo_invalid.xml"
)
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_LAST_ONE = (
    "/test_files/ccmp/response/error_delete_conference_user_last_participant.xml"
)
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_CONFERENCE_IN_PAST = (
    "/test_files/ccmp/response/success_delete_conference_user_conference_in_past.xml"
)

# TODO : Add case asker is normal / administrator / creator and asked new is normal/administrator


# --------------------------
# ---- DELETE OPERATION ----
# --------------------------

# --- Himself


def test_CCMP_delete_user_himself():
    """CCMP: Remove himself from a conference"""
    with TestClient(app) as client:
        # Create the conference user
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_HIMSELF)
        expectedResult = getFileContentAsString(path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_HIMSELF)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResult)
        assert response.status_code == 400


def test_CCMP_delete_user_himself_not_in_conference():
    """CCMP: Remove himself from a conference but is not in conference"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_HIMSELF_NOT_IN_CONFERENCE
        )
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_HIMSELF_NOT_IN_CONFERENCE
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_delete_user_himself_with_userinfo():
    """CCMP: Remove himself from a conference but include unexpected userInfo"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_HIMSELF_WITH_USERINFO
        )
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_HIMSELF_WITH_USERINFO
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_delete_user_himself_conference_does_not_exist():
    """CCMP: Remove user himself form a conference but conference does not exist"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_HIMSELF_CONFERENCE_NOT_EXIST
        )
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_HIMSELF_CONFERENCE_NOT_EXIST
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


# --- Other


def test_CCMP_delete_other_user():
    """CCMP: Remove other user from a conference"""
    with TestClient(app) as client:
        # Create the conference user
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_OTHER)
        expectedResult = getFileContentAsString(path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_OTHER)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResult)
        assert response.status_code == 200


def test_CCMP_delete_other_user_not_in_conference():
    """CCMP: Remove other user from a conference but user is not in conference"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_OTHER_NOT_IN_CONFERENCE
        )
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_OTHER_NOT_IN_CONFERENCE
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 404


def test_CCMP_delete_other_user_not_exist():
    """CCMP: Remove other user from a conference but user does not exist"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_OTHER_USER_NOT_EXIST)
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_OTHER_USER_NOT_EXIST
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 404


def test_CCMP_delete_other_user_conference_does_not_exist():
    """CCMP: Remove other user from a conference but conference does not exist"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_OTHER_CONFERENCE_NOT_EXIST
        )
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_OTHER_CONFERENCE_NOT_EXIST
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 404


def test_CCMP_delete_user_not_allowed():
    """CCMP: Delete user but asker is not allowed"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_OTHER_NOT_ALLOWED)
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_OTHER_NOT_ALLOWED
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 426


# --- Common


def test_CCMP_delete_user_no_confid():
    """CCMP: Delete user information of a conference but confobjid is missing"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_NO_CONFID)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_NO_CONFID)
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_delete_user_no_userid():
    """CCMP: Delete user information about himself but userid is missing"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_NO_USERID)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_NO_USERID)
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_delete_user_conference_multiple_userinfo():
    """CCMP: Delete user information of a conference provide multiple userinfo"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_MULTIPLE_USERINFO)
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_MULTIPLE_USERINFO
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_delete_user_conference_userinfo_invalid():
    """CCMP: Delete user information of a conference provide multiple userinfo"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_USERINFO_INVALID)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_USERINFO_INVALID)
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_delete_last_user():
    """CCMP: Delete the last user from a conference"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_LAST_ONE)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_LAST_ONE)
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_delete_user_conference_in_the_past():
    """CCMP: Delete user in a past conference"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_CONFERENCE_IN_PAST)
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_CONFERENCE_IN_PAST
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 200
