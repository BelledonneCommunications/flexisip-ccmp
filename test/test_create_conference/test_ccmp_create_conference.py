# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import os
from test.utils import compare_two_xml_str, get_file_content_as_string, get_valid_token
from test.dependency import app_without_auth
from fastapi.testclient import TestClient
from flexisipccmp.Utils.FieldsUtils import FieldsUtils


path = os.path.dirname(os.path.abspath(__file__))

VALID_TOKEN = get_valid_token()

VALID_HEADER = {
    "Authorization": f"Bearer {VALID_TOKEN}",
    "Content-type": "application/ccmp+xml",
}

# --- File Path
# XML Request
PATH_CCMP_REQUEST_CREATE_CONFERENCE_DISPLAY_TEXT_EMPTY = (
    "/test_files/ccmp/request/create_conference_display_text_empty.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_TIME_FORMAT_INCORRECT = (
    "/test_files/ccmp/request/create_conference_time_format_incorrect.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_IN_PAST = (
    "/test_files/ccmp/request/create_conference_in_past.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_END_BEFORE_BEGIN = (
    "/test_files/ccmp/request/create_conference_end_before_begin.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_NO_USER = (
    "/test_files/ccmp/request/create_conference_no_user.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_TOO_MANY_USERS = (
    "/test_files/ccmp/request/create_conference_too_many_users.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_CLONNING_UNEXISTING_CONFERENCE = (
    "/test_files/ccmp/request/create_conference_clonning_unexisting_conference.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_CLONNING_EXISTING_CONFERENCE = (
    "/test_files/ccmp/request/create_conference_clonning_existing_conference.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_CLONNING_DEFAULT_CONFERENCE = (
    "/test_files/ccmp/request/create_conference_clonning_default_conference.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_CLONNING_IMPLICIT_MAX_FIELDS = (
    "/test_files/ccmp/request/create_conference_clonning_implicit_max_fields.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_CLONNING_IMPLICIT_MIN_FIELDS = (
    "/test_files/ccmp/request/create_conference_clonning_implicit_min_fields.xml"
)
PATH_CCMP_REQUEST_CREATE_CONFERENCE_ENTITY_INCORRECT = (
    "/test_files/ccmp/request/create_conference_entity_incorrect.xml"
)
# XML Response
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_DISPLAY_TEXT_EMPTY = (
    "/test_files/ccmp/response/error_create_conference_display_text_empty.xml"
)
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_TIME_FORMAT_INCORRECT = (
    "/test_files/ccmp/response/error_create_conference_time_format_incorrect.xml"
)
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_END_BEFORE_BEGIN = (
    "/test_files/ccmp/response/error_create_conference_end_before_begin.xml"
)
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_NO_USER = (
    "/test_files/ccmp/response/error_create_conference_no_user.xml"
)
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_TOO_MANY_USERS = (
    "/test_files/ccmp/response/error_create_conference_too_many_users.xml"
)
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_CLONNING_UNEXISTING_CONFERENCE = "/test_files/ccmp/response/error_create_conference_clonning_unexisting_conference.xml"
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_CLONNING_EXISTING_CONFERENCE = (
    "/test_files/ccmp/response/error_create_conference_clonning_existing_conference.xml"
)
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_CLONNING_DEFAULT_CONFERENCE = (
    "/test_files/ccmp/response/error_create_conference_clonning_default_conference.xml"
)
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_ENTITY_INCORRECT = (
    "/test_files/ccmp/response/error_create_conference_entity_incorrect.xml"
)
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_CLONNING_IMPLICIT_MAX_FIELDS = "/test_files/ccmp/response/success_create_conference_clonning_implicit_max_fields.xml"
PATH_CCMP_RESPONSE_CREATE_CONFERENCE_CLONNING_IMPLICIT_MIN_FIELDS = "/test_files/ccmp/response/success_create_conference_clonning_implicit_min_fields.xml"


def test_CCMP_create_conference_entity_name_incorrect(app_without_auth):
    """CCMP: Create a conference but use an entity name not of the autogenerate format"""

    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_ENTITY_INCORRECT
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_ENTITY_INCORRECT
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_create_conference_display_text_empty(app_without_auth):
    """CCMP: Create a conference but display text is empty"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_DISPLAY_TEXT_EMPTY
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_DISPLAY_TEXT_EMPTY
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_create_conference_time_format_is_not_correct(app_without_auth):
    """CCMP: Create a conference and time format is not a valid icalendar object"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_TIME_FORMAT_INCORRECT
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_TIME_FORMAT_INCORRECT
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_create_conference_in_past(app_without_auth):
    """CCMP: Create a conference in the past"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_IN_PAST
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert response.status_code == 200


def test_CCMP_create_conference_with_end_before_begin(app_without_auth):
    """CCMP: Create a conference with the end time after the begin time"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_END_BEFORE_BEGIN
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_END_BEFORE_BEGIN
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_create_conference_without_user(app_without_auth):
    """CCMP: Create a conference without user"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_NO_USER
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_NO_USER
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_create_conference_clonning_an_unexisting_conference(app_without_auth):
    """CCMP: Create a conference by clonning an unexistsing conference"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_CLONNING_UNEXISTING_CONFERENCE
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_CLONNING_UNEXISTING_CONFERENCE
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_create_conference_clonning_a_conference(app_without_auth):
    """CCMP: Create a conference by clonning an existing conference"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_CLONNING_EXISTING_CONFERENCE
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_CLONNING_EXISTING_CONFERENCE
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_create_conference_clonning_default_conference(app_without_auth):
    """CCMP: Create a conference by clonning the default conference"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_CLONNING_DEFAULT_CONFERENCE
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_CLONNING_DEFAULT_CONFERENCE
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def generateXCONObjIDMock(cls, *args, **kwargs):
    return "xcon:my_xcon_value@sip.linphone.org"


def test_CCMP_create_conference_implicit_with_minimal_fields(app_without_auth):
    """CCMP: Create a conference with the minimal fields"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_CLONNING_IMPLICIT_MIN_FIELDS
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_CLONNING_IMPLICIT_MIN_FIELDS
        )
        FieldsUtils._instance.generateXCONObjID = generateXCONObjIDMock
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 200


def test_CCMP_create_conference_implicit_with_all_fields(app_without_auth):
    """CCMP: Create a conference with all fields"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_CREATE_CONFERENCE_CLONNING_IMPLICIT_MAX_FIELDS
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_CREATE_CONFERENCE_CLONNING_IMPLICIT_MAX_FIELDS
        )
        FieldsUtils._instance.generateXCONObjID = generateXCONObjIDMock
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 200
