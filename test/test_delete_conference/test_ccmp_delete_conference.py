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
PATH_CCMP_REQUEST_CREATE_CONFERENCE = "/../common/ccmp/request/create_conference.xml"
# XML Request
PATH_CCMP_REQUEST_DELETE_CONFERENCE = "/test_files/ccmp/request/delete_conference.xml"
PATH_CCMP_REQUEST_DELETE_CONFERENCE_NOT_EXIST = (
    "/test_files/ccmp/request/delete_conference_not_exist.xml"
)
PATH_CCMP_REQUEST_DELETE_CONFERENCE_NO_USERID = (
    "/test_files/ccmp/request/delete_conference_no_userid.xml"
)
PATH_CCMP_REQUEST_DELETE_CONFERENCE_NO_CONFID = (
    "/test_files/ccmp/request/delete_conference_no_confid.xml"
)
PATH_CCMP_REQUEST_DELETE_CONFERENCE_NOT_ALLOWED = (
    "/test_files/ccmp/request/delete_conference_not_allowed.xml"
)
PATH_CCMP_REQUEST_DELETE_CONFERENCE_IN_PAST = (
    "/test_files/ccmp/request/delete_conference_in_past.xml"
)
# XML Response
PATH_CCMP_RESPONSE_DELETE_CONFERENCE = (
    "/test_files/ccmp/response/success_delete_conference.xml"
)
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_NOT_EXIST = (
    "/test_files/ccmp/response/error_delete_conference_not_exist.xml"
)
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_NO_USERID = (
    "/test_files/ccmp/response/error_delete_conference_no_userid.xml"
)
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_NO_CONFID = (
    "/test_files/ccmp/response/error_delete_conference_no_confid.xml"
)
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_NOT_ALLOWED = (
    "/test_files/ccmp/response/error_delete_conference_not_allowed.xml"
)
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_IN_PAST = (
    "/test_files/ccmp/response/success_delete_conference_in_past.xml"
)


def test_CCMP_delete_conference(app_without_auth):
    """CCMP: Delete a conference"""
    with TestClient(app_without_auth) as client:
        # Replace it in the delete ccmp request / response
        deleteRequestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 200


def test_CCMP_delete_conference_in_past(app_without_auth):
    """CCMP: Delete a conference in the past"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_IN_PAST
        )
        expectedResult = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_IN_PAST
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResult)
        assert response.status_code == 200


def test_CCMP_delete_conference_not_exist(app_without_auth):
    """CCMP: Delete a conference hat does not exist"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_NOT_EXIST
        )
        expectedResult = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_NOT_EXIST
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResult)
        assert response.status_code == 404


def test_CCMP_delete_conference_no_userid(app_without_auth):
    """CCMP: Delete a conference without userId parameter"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_NO_USERID
        )
        expectedResult = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_NO_USERID
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResult)
        assert response.status_code == 400


def test_CCMP_delete_conference_no_confid(app_without_auth):
    """CCMP: Delete a conference without confId parameter"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_NO_CONFID
        )
        expectedResult = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_NO_CONFID
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResult)
        assert response.status_code == 400


def test_CCMP_delete_conference_not_allowed(app_without_auth):
    """CCMP: Delete a conference but the user is not allowed to perform this action"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_NOT_ALLOWED
        )
        expectedResult = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_NOT_ALLOWED
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResult)
        assert response.status_code == 426
