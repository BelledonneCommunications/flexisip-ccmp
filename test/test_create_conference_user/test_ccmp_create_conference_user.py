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
PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_HIMSELF_WITHOUT_USERINFO = (
    "/test_files/ccmp/request/create_conference_user_himself_no_userinfo.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_HIMSELF_WITH_USERINFO = (
    "/test_files/ccmp/request/create_conference_user_himself_with_userinfo.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_HIMSELF_ALREADY_IN_CONFERENCE = (
    "/test_files/ccmp/request/create_conference_user_himself_already_in_conference.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_HIMSELF_CONFERENCE_NOT_EXIST = (
    "/test_files/ccmp/request/create_conference_user_himself_conference_not_exist.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_OTHER = (
    "/test_files/ccmp/request/create_conference_user_other.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_OTHER_ALREADY_IN_CONFERENCE = (
    "/test_files/ccmp/request/create_conference_user_other_already_in_conference.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_OTHER_USER_NOT_EXIST = (
    "/test_files/ccmp/request/create_conference_user_other_user_not_exist.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_OTHER_CONFERENCE_NOT_EXIST = (
    "/test_files/ccmp/request/create_conference_user_other_conference_not_exist.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_HIMSELF_UNKNOWN = (
    "/test_files/ccmp/request/create_conference_user_unknown_himself.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_HIMSELF_UNKNOWN_NO_USERINFO = (
    "/test_files/ccmp/request/create_conference_user_unknown_himself_no_userinfo.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_OTHER_UNALLOWED = (
    "/test_files/ccmp/request/create_conference_user_other_not_allowed.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_OTHER_UNKNOWN = (
    "/test_files/ccmp/request/create_conference_user_unknown_other.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_CONFERENCE_IN_PAST = (
    "/test_files/ccmp/request/create_conference_user_conference_in_past.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_NO_CONFID = (
    "/test_files/ccmp/request/create_conference_user_no_confid.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_USERINFO_INVALID = (
    "/test_files/ccmp/request/create_conference_user_userinfo_invalid.xml"
)

# XML Response
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_HIMSELF_WITHOUT_USERINFO = (
    "/test_files/ccmp/response/error_create_conference_user_himself_no_userinfo.xml"
)
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_HIMSELF_WITH_USERINFO = (
    "/test_files/ccmp/response/error_create_conference_user_himself_with_userinfo.xml"
)
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_HIMSELF_ALREADY_IN_CONFERENCE = "/test_files/ccmp/response/error_create_conference_user_himself_already_in_conference.xml"
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_HIMSELF_CONFERENCE_NOT_EXIST = "/test_files/ccmp/response/error_create_conference_user_himself_conference_not_exist.xml"
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_OTHER = (
    "/test_files/ccmp/response/success_create_conference_user_other.xml"
)
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_OTHER_ALREADY_IN_CONFERENCE = "/test_files/ccmp/response/error_create_conference_user_other_already_in_conference.xml"
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_OTHER_USER_NOT_EXIST = (
    "/test_files/ccmp/response/success_create_conference_user_other_user_not_exist.xml"
)
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_OTHER_CONFERENCE_NOT_EXIST = "/test_files/ccmp/response/error_create_conference_user_other_conference_not_exist.xml"
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_HIMSELF_UNKNOWN = (
    "/test_files/ccmp/response/error_create_conference_user_unknown_himself.xml"
)
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_OTHER_UNALLOWED = (
    "/test_files/ccmp/response/error_create_conference_user_other_not_allowed.xml"
)
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_HIMSELF_UNKNOWN_NO_USERINFO = "/test_files/ccmp/response/error_create_conference_user_unknown_himself_no_userinfo.xml"
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_OTHER_UNKNOWN = (
    "/test_files/ccmp/response/error_create_conference_user_unknown_other.xml"
)
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_CONFERENCE_IN_PAST = (
    "/test_files/ccmp/response/success_create_conference_user_conference_in_past.xml"
)
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_NO_CONFID = (
    "/test_files/ccmp/response/error_create_conference_user_no_confid.xml"
)
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_USERINFO_INVALID = (
    "/test_files/ccmp/response/error_create_conference_user_userinfo_invalid.xml"
)

# TODO : Add case asker is normal / administrator / creator and asked new is normal/administrator
# TODO : Add case asker not in conference

# --------------------------
# ---- CREATE OPERATION ----
# --------------------------

# --- Himself


def test_CCMP_add_user_himself_without_userinfo(app_without_auth):
    """CCMP: Add user himself in a conference without userInfo"""
    with TestClient(app_without_auth) as client:
        # Create the conference user
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_HIMSELF_WITHOUT_USERINFO
        )
        expectedResult = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_HIMSELF_WITHOUT_USERINFO
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResult)
        assert response.status_code == 400


def test_CCMP_add_user_himself_with_userinfo(app_without_auth):
    """CCMP: Add user himself with userinfo in a conference"""
    with TestClient(app_without_auth) as client:
        # Create the conference user
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_HIMSELF_WITH_USERINFO
        )
        expectedResult = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_HIMSELF_WITH_USERINFO
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResult)
        assert response.status_code == 400


def test_CCMP_add_user_himself_already_in_conference(app_without_auth):
    """CCMP: Add user himself but user already exist in conference"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path
            + PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_HIMSELF_ALREADY_IN_CONFERENCE
        )
        expectedResponseBody = get_file_content_as_string(
            path
            + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_HIMSELF_ALREADY_IN_CONFERENCE
        )
        # Test the create request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_add_user_himself_conference_not_exist(app_without_auth):
    """CCMP: Add user himself in a conference that does not exist"""
    with TestClient(app_without_auth) as client:
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_HIMSELF_CONFERENCE_NOT_EXIST
        )
        expectedResponseBody = get_file_content_as_string(
            path
            + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_HIMSELF_CONFERENCE_NOT_EXIST
        )
        # Test the create request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


# --- Other


def test_CCMP_add_other_user(app_without_auth):
    """CCMP: Add other user in a conference"""
    with TestClient(app_without_auth) as client:
        # Create the conference user
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_OTHER
        )
        expectedResult = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_OTHER
        )

        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResult)
        assert response.status_code == 200


def test_CCMP_add_other_user_already_in_conference(app_without_auth):
    """CCMP: Add other user that is already in the conference"""
    with TestClient(app_without_auth) as client:
        # Create the conference user
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_OTHER_ALREADY_IN_CONFERENCE
        )
        expectedResult = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_OTHER_ALREADY_IN_CONFERENCE
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResult)
        assert response.status_code == 400


def test_CCMP_add_other_user_not_exist(app_without_auth):
    """CCMP: Add other user in a conference but user does not exist"""
    with TestClient(app_without_auth) as client:
        # Create the conference user
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_OTHER_USER_NOT_EXIST
        )
        expectedResult = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_OTHER_USER_NOT_EXIST
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResult)
        assert response.status_code == 200


def test_CCMP_add_other_user_not_allowed(app_without_auth):
    """CCMP: Add other user in a conference but user is not allowed to perform this action"""
    with TestClient(app_without_auth) as client:
        # Create the conference user
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_OTHER_UNALLOWED
        )
        expectedResult = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_OTHER_UNALLOWED
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResult)
        assert response.status_code == 426


def test_CCMP_add_other_user_conference_not_exist(app_without_auth):
    """CCMP: Add other user in a conference that does not exist"""
    with TestClient(app_without_auth) as client:
        # Create the conference user
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_OTHER_CONFERENCE_NOT_EXIST
        )
        expectedResult = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_OTHER_CONFERENCE_NOT_EXIST
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResult)
        assert response.status_code == 404


# --- Himself without xcon-id


def test_CCMP_add_user_himself_unknown(app_without_auth):
    """CCMP: Add user himself in a conference but no userId is specified"""
    with TestClient(app_without_auth) as client:
        # Create the conference user
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_HIMSELF_UNKNOWN
        )
        expectedResult = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_HIMSELF_UNKNOWN
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResult)
        assert response.status_code == 400


def test_CCMP_add_user_himself_unknown_no_userinfo(app_without_auth):
    """CCMP: Add user himself in a conference but no userId and user info are specified"""
    with TestClient(app_without_auth) as client:
        # Create the conference user
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_HIMSELF_UNKNOWN_NO_USERINFO
        )
        expectedResult = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_HIMSELF_UNKNOWN_NO_USERINFO
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResult)
        assert response.status_code == 400


# --- Other unknown xcon-id


def test_CCMP_add_user_other_unknown_xconuserid(app_without_auth):
    """CCMP: Add other user but xcon-userid is unknown"""
    with TestClient(app_without_auth) as client:
        # Create the conference user
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_OTHER_UNKNOWN
        )
        expectedResult = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_OTHER_UNKNOWN
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResult)
        assert response.status_code == 400


# --- Global


def test_CCMP_add_user_no_confid(app_without_auth):
    """CCMP: Add user to a conference but confid is missing"""
    with TestClient(app_without_auth) as client:
        # Create the conference user
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_NO_CONFID
        )
        expectedResult = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_NO_CONFID
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResult)
        assert response.status_code == 400


def test_CCMP_add_user_confinfo_invalid(app_without_auth):
    """CCMP: Add user to a conference but userinfo is invalid"""
    with TestClient(app_without_auth) as client:
        # Create the conference user
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_USERINFO_INVALID
        )
        expectedResult = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_USERINFO_INVALID
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResult)
        assert response.status_code == 400


def test_CCMP_add_user_conference_in_the_past(app_without_auth):
    """CCMP: Add user to a past conference"""
    with TestClient(app_without_auth) as client:
        # Create the conference user
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_USER_CONFERENCE_IN_PAST
        )
        expectedResult = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_USER_CONFERENCE_IN_PAST
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResult)
        assert response.status_code == 200
