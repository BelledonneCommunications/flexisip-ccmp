# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import os
from test.utils import (
    compare_two_xml_str,
    get_file_content_as_string,
    get_valid_token,
)
from test.dependency import app_without_auth
from fastapi.testclient import TestClient


path = os.path.dirname(os.path.abspath(__file__))

VALID_TOKEN = get_valid_token()

VALID_HEADER = {
    "Authorization": f"Bearer {VALID_TOKEN}",
    "Content-type": "application/ccmp+xml",
}

# --- File Path
# XML Request
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_LIST_BY_TITLE = (
    "/test_files/ccmp/request/retrieve_conference_list_by_title.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_LIST_BY_USER = (
    "/test_files/ccmp/request/retrieve_conference_list_by_user.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_LIST_MULTIPLE_QUERY = (
    "/test_files/ccmp/request/retrieve_conference_list_multiple_query.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_LIST_INVALID_XPATH = (
    "/test_files/ccmp/request/retrieve_conference_list_invalid_xpath.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_LIST_INVALID_XPATH_2 = (
    "/test_files/ccmp/request/retrieve_conference_list_invalid_xpath_2.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_LIST_XPATH_EMPTY = (
    "/test_files/ccmp/request/retrieve_conference_list_xpath_empty.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_LIST_NO_XPATH = (
    "/test_files/ccmp/request/retrieve_conference_list_no_xpath.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_LIST_NO_MATCH = (
    "/test_files/ccmp/request/retrieve_conference_list_no_match.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_LIST_NO_USERID = (
    "/test_files/ccmp/request/retrieve_conference_list_no_userid.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_LIST_WITH_CONFID = (
    "/test_files/ccmp/request/retrieve_conference_list_with_confid.xml"
)
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_LIST_WITH_OPERATION = (
    "/test_files/ccmp/request/retrieve_conference_list_with_operation.xml"
)

# XML Response
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_LIST_BY_TITLE = (
    "/test_files/ccmp/response/success_retrieve_conference_list_by_title.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_LIST_BY_USER = (
    "/test_files/ccmp/response/success_retrieve_conference_list_by_user.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_LIST_MULTIPLE_QUERY = (
    "/test_files/ccmp/response/success_retrieve_conference_list_multiple_query.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_LIST_INVALID_XPATH = (
    "/test_files/ccmp/response/error_retrieve_conference_list_invalid_xpath.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_LIST_INVALID_XPATH_2 = (
    "/test_files/ccmp/response/error_retrieve_conference_list_invalid_xpath_2.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_LIST_NO_XPATH = (
    "/test_files/ccmp/response/success_retrieve_conference_list_no_xpath.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_LIST_NO_MATCH = (
    "/test_files/ccmp/response/error_retrieve_conference_list_no_match.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_LIST_NO_USERID = (
    "/test_files/ccmp/response/error_retrieve_conference_list_no_userid.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_LIST_WITH_CONFID = (
    "/test_files/ccmp/response/error_retrieve_conference_list_with_confid.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_LIST_WITH_OPERATION = (
    "/test_files/ccmp/response/error_retrieve_conference_list_with_operation.xml"
)


def test_CCMP_retrieve_conference_list_invalid_xpath(app_without_auth):
    """CCMP: Retrieve a conference list with an invalid xpath parameter"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_LIST_INVALID_XPATH
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_LIST_INVALID_XPATH
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_retrieve_conference_list_invalid_xpath_2(app_without_auth):
    """CCMP: Retrieve a conference list with an invalid xpath parameter 2"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_LIST_INVALID_XPATH_2
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_LIST_INVALID_XPATH_2
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_retrieve_conference_list_empty_xpath(app_without_auth):
    """CCMP: Retrieve a conference list with an xpath parameter empty"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_LIST_XPATH_EMPTY
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_LIST_NO_XPATH
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 200


def test_CCMP_retrieve_conference_list_no_xpath(app_without_auth):
    """CCMP: Retrieve a conference list with a missing xpath parameter"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_LIST_NO_XPATH
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_LIST_NO_XPATH
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 200


def test_CCMP_retrieve_conference_list_no_match(app_without_auth):
    """CCMP: Retrieve a conference list with no match"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_LIST_NO_MATCH
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_LIST_NO_MATCH
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 200


def test_CCMP_retrieve_conference_list_by_title(app_without_auth):
    """CCMP: Retrieve a conference list by there title"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_LIST_BY_TITLE
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_LIST_BY_TITLE
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 200


def test_CCMP_retrieve_conference_list_by_user(app_without_auth):
    """CCMP: Retrieve a conference list by there user"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_LIST_BY_USER
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_LIST_BY_USER
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 200


def test_CCMP_retrieve_conference_list_multiple_filer(app_without_auth):
    """CCMP: Retrieve a conference list by there title AND user"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_LIST_MULTIPLE_QUERY
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_LIST_MULTIPLE_QUERY
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 200


def test_CCMP_retrieve_conference_list_no_userid(app_without_auth):
    """CCMP: Retrieve a conference list but confuserId is missing"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_LIST_NO_USERID
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_LIST_NO_USERID
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_retrieve_conference_list_with_confid(app_without_auth):
    """CCMP: Retrieve a conference list and but confObjId is unexpected"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_LIST_WITH_CONFID
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_LIST_WITH_CONFID
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_retrieve_conference_list_with_operation(app_without_auth):
    """CCMP: Retrieve a conference list and but operation is unexpected"""
    with TestClient(app_without_auth) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_LIST_WITH_OPERATION
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_LIST_WITH_OPERATION
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400
