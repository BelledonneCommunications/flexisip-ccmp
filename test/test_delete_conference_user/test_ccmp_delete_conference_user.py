# Copyright (C) 2010-2025 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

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
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_HIMSELF = (
    "/test_files/ccmp/request/delete_conference_user_himself.xml"
)
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_HIMSELF_NOT_IN_CONFERENCE = (
    "/test_files/ccmp/request/delete_conference_user_himself_not_in_conference.xml"
)
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_HIMSELF_WITH_USERINFO = (
    "/test_files/ccmp/request/delete_conference_user_himself_with_userinfo.xml"
)
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_HIMSELF_CONFERENCE_NOT_EXIST = (
    "/test_files/ccmp/request/delete_conference_user_himself_conference_not_exist.xml"
)
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_OTHER = (
    "/test_files/ccmp/request/delete_conference_user_other.xml"
)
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
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_NO_CONFID = (
    "/test_files/ccmp/request/delete_conference_user_no_confid.xml"
)
PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_NO_USERID = (
    "/test_files/ccmp/request/delete_conference_user_no_userid.xml"
)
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
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_HIMSELF = (
    "/test_files/ccmp/response/error_delete_conference_user_himself.xml"
)
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_HIMSELF_NOT_IN_CONFERENCE = "/test_files/ccmp/response/error_delete_conference_user_himself_not_in_conference.xml"
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_HIMSELF_WITH_USERINFO = (
    "/test_files/ccmp/response/error_delete_conference_user_himself_with_userinfo.xml"
)
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_HIMSELF_CONFERENCE_NOT_EXIST = "/test_files/ccmp/response/error_delete_conference_user_himself_conference_not_exist.xml"
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_OTHER = (
    "/test_files/ccmp/response/success_delete_conference_user_other.xml"
)
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_OTHER_NOT_IN_CONFERENCE = (
    "/test_files/ccmp/response/error_delete_conference_user_other_not_in_conference.xml"
)
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_OTHER_USER_NOT_EXIST = (
    "/test_files/ccmp/response/error_delete_conference_user_other_user_not_exist.xml"
)
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_OTHER_CONFERENCE_NOT_EXIST = "/test_files/ccmp/response/error_delete_conference_user_other_conference_not_exist.xml"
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


def test_CCMP_delete_user_himself(app_without_auth):
    """CCMP: Remove himself from a conference"""
    with TestClient(app_without_auth) as client:
        # Create the conference user
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_HIMSELF
        )
        expectedResult = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_HIMSELF
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResult)
        assert response.status_code == 400


def test_CCMP_delete_user_himself_not_in_conference(app_without_auth):
    """CCMP: Remove himself from a conference but is not in conference"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_HIMSELF_NOT_IN_CONFERENCE
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_HIMSELF_NOT_IN_CONFERENCE
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_delete_user_himself_with_userinfo(app_without_auth):
    """CCMP: Remove himself from a conference but include unexpected userInfo"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_HIMSELF_WITH_USERINFO
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_HIMSELF_WITH_USERINFO
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_delete_user_himself_conference_does_not_exist(app_without_auth):
    """CCMP: Remove user himself form a conference but conference does not exist"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_HIMSELF_CONFERENCE_NOT_EXIST
        )
        expectedResponseBody = get_file_content_as_string(
            path
            + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_HIMSELF_CONFERENCE_NOT_EXIST
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


# --- Other


def test_CCMP_delete_other_user(app_without_auth):
    """CCMP: Remove other user from a conference"""
    with TestClient(app_without_auth) as client:
        # Create the conference user
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_OTHER
        )
        expectedResult = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_OTHER
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResult)
        assert response.status_code == 200


def test_CCMP_delete_other_user_not_in_conference(app_without_auth):
    """CCMP: Remove other user from a conference but user is not in conference"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_OTHER_NOT_IN_CONFERENCE
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_OTHER_NOT_IN_CONFERENCE
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 404


def test_CCMP_delete_other_user_not_exist(app_without_auth):
    """CCMP: Remove other user from a conference but user does not exist"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_OTHER_USER_NOT_EXIST
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_OTHER_USER_NOT_EXIST
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 404


def test_CCMP_delete_other_user_conference_does_not_exist(app_without_auth):
    """CCMP: Remove other user from a conference but conference does not exist"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_OTHER_CONFERENCE_NOT_EXIST
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_OTHER_CONFERENCE_NOT_EXIST
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 404


def test_CCMP_delete_user_not_allowed(app_without_auth):
    """CCMP: Delete user but asker is not allowed"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_OTHER_NOT_ALLOWED
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_OTHER_NOT_ALLOWED
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 426


# --- Common


def test_CCMP_delete_user_no_confid(app_without_auth):
    """CCMP: Delete user information of a conference but confobjid is missing"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_NO_CONFID
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_NO_CONFID
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_delete_user_no_userid(app_without_auth):
    """CCMP: Delete user information about himself but userid is missing"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_NO_USERID
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_NO_USERID
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_delete_user_conference_multiple_userinfo(app_without_auth):
    """CCMP: Delete user information of a conference provide multiple userinfo"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_MULTIPLE_USERINFO
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_MULTIPLE_USERINFO
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_delete_user_conference_userinfo_invalid(app_without_auth):
    """CCMP: Delete user information of a conference provide multiple userinfo"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_USERINFO_INVALID
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_USERINFO_INVALID
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_delete_last_user(app_without_auth):
    """CCMP: Delete the last user from a conference"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_LAST_ONE
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_LAST_ONE
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_delete_user_conference_in_the_past(app_without_auth):
    """CCMP: Delete user in a past conference"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_USER_CONFERENCE_IN_PAST
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_USER_CONFERENCE_IN_PAST
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 200
