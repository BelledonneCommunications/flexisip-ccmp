# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import os
from test.utils import compare_two_xml_str, get_file_content_as_string, get_valid_token
from test.dependency import app_without_auth
from fastapi.testclient import TestClient


path = os.path.dirname(os.path.abspath(__file__))

VALID_TOKEN = get_valid_token()

VALID_HEADER = {
    "Authorization": f"Bearer {VALID_TOKEN}",
    "Content-type": "application/ccmp+xml",
}

# --- File Path
# Common
PATH_CCMP_REQUEST_CREATE_CONFERENCE_OTHER_USER = (
    "/../common/ccmp/request/create_conference_other_user.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE = "/../common/ccmp/request/create_conference.xml"

# XML Request
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_HIMSELF = (
    "/test_files/ccmp/request/update_conference_user_himself.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_HIMSELF_WITHOUT_USERINFO = (
    "/test_files/ccmp/request/update_conference_user_himself_without_userinfo.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_HIMSELF_NOT_IN_CONFERENCE = (
    "/test_files/ccmp/request/update_conference_user_himself_not_in_conference.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_HIMSELF_CONFERENCE_NOT_EXIST = (
    "/test_files/ccmp/request/update_conference_user_himself_conference_not_exist.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_HIMSELF_NOT_ALLOWED = (
    "/test_files/ccmp/request/update_conference_user_himself_not_allowed.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_OTHER = (
    "/test_files/ccmp/request/update_conference_user_other.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_OTHER_NOT_IN_CONFERENCE = (
    "/test_files/ccmp/request/update_conference_user_other_not_in_conference.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_OTHER_USER_NOT_EXIST = (
    "/test_files/ccmp/request/update_conference_user_other_user_not_exist.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_OTHER_CONFERENCE_NOT_EXIST = (
    "/test_files/ccmp/request/update_conference_user_other_conference_not_exist.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_OTHER_NOT_ALLOWED = (
    "/test_files/ccmp/request/update_conference_user_other_not_allowed.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_NO_USERID = (
    "/test_files/ccmp/request/update_conference_user_no_userid.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_NO_CONFID = (
    "/test_files/ccmp/request/update_conference_user_no_confid.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_USERINFO_INVALID = (
    "/test_files/ccmp/request/update_conference_user_userinfo_invalid.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_REMOVE_LAST_PARTICIPANT = (
    "/test_files/ccmp/request/update_conference_user_remove_last_participant.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_CONFERENCE_IN_PAST = (
    "/test_files/ccmp/request/update_conference_user_conference_in_past.xml"
)

# XML Response
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_HIMSELF = (
    "/test_files/ccmp/response/success_update_conference_user_himself.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_HIMSELF_WITHOUT_USERINFO = "/test_files/ccmp/response/error_update_conference_user_himself_without_userinfo.xml"
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_HIMSELF_NOT_IN_CONFERENCE = "/test_files/ccmp/response/error_update_conference_user_himself_not_in_conference.xml"
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_HIMSELF_CONFERENCE_NOT_EXIST = "/test_files/ccmp/response/error_update_conference_user_himself_conference_not_exist.xml"
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_HIMSELF_NOT_ALLOWED = (
    "/test_files/ccmp/response/error_update_conference_user_himself_not_allowed.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_OTHER = (
    "/test_files/ccmp/response/success_update_conference_user_other.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_OTHER_NOT_IN_CONFERENCE = (
    "/test_files/ccmp/response/error_update_conference_user_other_not_in_conference.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_OTHER_USER_NOT_EXIST = (
    "/test_files/ccmp/response/error_update_conference_user_other_user_not_exist.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_OTHER_CONFERENCE_NOT_EXIST = "/test_files/ccmp/response/error_update_conference_user_other_conference_not_exist.xml"
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_OTHER_NOT_ALLOWED = (
    "/test_files/ccmp/response/error_update_conference_user_other_not_allowed.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_NO_USERID = (
    "/test_files/ccmp/response/error_update_conference_user_no_userid.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_NO_CONFID = (
    "/test_files/ccmp/response/error_update_conference_user_no_confid.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_USERINFO_INVALID = (
    "/test_files/ccmp/response/error_update_conference_user_userinfo_invalid.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_REMOVE_LAST_PARTICIPANT = (
    "/test_files/ccmp/response/error_update_conference_user_remove_last_participant.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_CONFERENCE_IN_PAST = (
    "/test_files/ccmp/response/success_update_conference_user_conference_in_past.xml"
)

# TODO : Add case asker is normal / administrator / creator and asked new is normal/administrator
# TODO : Add case asker not in conference


# --------------------------
# ---- UPDATE OPERATION ----
# --------------------------

# --- Himself


def test_CCMP_update_user_himself(app_without_auth):
    """CCMP: Update user information about himself"""
    with TestClient(app_without_auth) as client:
        # Update the conference user
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_HIMSELF
        )
        expectedResult = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_HIMSELF
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResult)
        assert response.status_code == 200


def test_CCMP_update_user_himself_without_userinfo(app_without_auth):
    """CCMP: Update user information about himself but userInfo is missing"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_HIMSELF_WITHOUT_USERINFO
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_HIMSELF_WITHOUT_USERINFO
        )
        # Test the create request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_update_user_himself_not_in_conference(app_without_auth):
    """CCMP: Update user information about himself but is not in conference"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_HIMSELF_NOT_IN_CONFERENCE
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_HIMSELF_NOT_IN_CONFERENCE
        )
        # Test the create request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 426


def test_CCMP_update_user_himself_conference_does_not_exist(app_without_auth):
    """CCMP: Update user information about himself but conference does not exist"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_HIMSELF_CONFERENCE_NOT_EXIST
        )
        expectedResponseBody = get_file_content_as_string(
            path
            + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_HIMSELF_CONFERENCE_NOT_EXIST
        )
        # Test the create request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 404


def test_CCMP_update__user_himself_not_allowed(app_without_auth):
    """CCMP: Update other user information but user not allowed to execute this action"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_HIMSELF_NOT_ALLOWED
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_HIMSELF_NOT_ALLOWED
        )
        # Test the create request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 426


# --- Other


def test_CCMP_update_other_user(app_without_auth):
    """CCMP: Update other user information"""
    with TestClient(app_without_auth) as client:
        # Update the conference user
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_OTHER
        )
        expectedResult = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_OTHER
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResult)
        assert response.status_code == 200


def test_CCMP_update_other_user_not_in_conference(app_without_auth):
    """CCMP: Update other user information but user is not in the conference"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_OTHER_NOT_IN_CONFERENCE
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_OTHER_NOT_IN_CONFERENCE
        )
        # Test the create request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 404


def test_CCMP_update_other_user_not_exist(app_without_auth):
    """CCMP: Update other user information but user does not exist"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_OTHER_USER_NOT_EXIST
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_OTHER_USER_NOT_EXIST
        )
        # Test the create request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 404


def test_CCMP_update_other_user_conference_does_not_exist(app_without_auth):
    """CCMP: Update other user information but conference does not exist"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_OTHER_CONFERENCE_NOT_EXIST
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_OTHER_CONFERENCE_NOT_EXIST
        )
        # Test the create request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 404


def test_CCMP_update_other_user_not_allowed(app_without_auth):
    """CCMP: Update other user information but user not allowed to execute this action"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_OTHER_NOT_ALLOWED
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_OTHER_NOT_ALLOWED
        )
        # Test the create request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 426


# --- Global


def test_CCMP_update_user_missing_userid(app_without_auth):
    """CCMP: Update user information but userid is missing"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_NO_USERID
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_NO_USERID
        )
        # Test the create request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_update_user_missing_confid(app_without_auth):
    """CCMP: Update user information but confid is missing"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_NO_CONFID
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_NO_CONFID
        )
        # Test the create request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_update_user_invalid_userinfo(app_without_auth):
    """CCMP: Update user information but UserInfo element is incorrect"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_USERINFO_INVALID
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_USERINFO_INVALID
        )
        # Test the create request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_update_user_remove_last_participant(app_without_auth):
    """CCMP: Update user information but remove last participant"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_REMOVE_LAST_PARTICIPANT
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_REMOVE_LAST_PARTICIPANT
        )
        # Test the create request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_update_user_conference_in_the_past(app_without_auth):
    """CCMP: Update user information on a past conference"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_USER_CONFERENCE_IN_PAST
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_USER_CONFERENCE_IN_PAST
        )
        # Test the create request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 200
