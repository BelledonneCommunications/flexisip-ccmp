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
PATH_CCMP_REQUEST_CREATE_CONFERENCE = "/../common/request/create_conference.xml"
# XML Request
PATH_CCMP_REQUEST_DELETE_CONFERENCE = "/test_files/ccmp/request/delete_conference.xml"
PATH_CCMP_REQUEST_DELETE_CONFERENCE_NOT_EXIST = "/test_files/ccmp/request/delete_conference_not_exist.xml"
PATH_CCMP_REQUEST_DELETE_CONFERENCE_NO_USERID = "/test_files/ccmp/request/delete_conference_no_userid.xml"
PATH_CCMP_REQUEST_DELETE_CONFERENCE_NO_CONFID = "/test_files/ccmp/request/delete_conference_no_confid.xml"
PATH_CCMP_REQUEST_DELETE_CONFERENCE_NOT_ALLOWED = "/test_files/ccmp/request/delete_conference_not_allowed.xml"
PATH_CCMP_REQUEST_DELETE_CONFERENCE_IN_PAST = "/test_files/ccmp/request/delete_conference_in_past.xml"
# XML Response
PATH_CCMP_RESPONSE_DELETE_CONFERENCE = "/test_files/ccmp/response/success_delete_conference.xml"
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_NOT_EXIST = "/test_files/ccmp/response/error_delete_conference_not_exist.xml"
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_NO_USERID = "/test_files/ccmp/response/error_delete_conference_no_userid.xml"
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_NO_CONFID = "/test_files/ccmp/response/error_delete_conference_no_confid.xml"
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_NOT_ALLOWED = "/test_files/ccmp/response/error_delete_conference_not_allowed.xml"
PATH_CCMP_RESPONSE_DELETE_CONFERENCE_IN_PAST = "/test_files/ccmp/response/success_delete_conference_in_past.xml"


def test_CCMP_delete_conference():
    """CCMP: Delete a conference"""
    with TestClient(app) as client:
        # Replace it in the delete ccmp request / response
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_DELETE_CONFERENCE)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE)
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 200


def test_CCMP_delete_conference_in_past():
    """CCMP: Delete a conference in the past"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_IN_PAST)
        expectedResult = getFileContentAsString(path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_IN_PAST)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResult)
        assert response.status_code == 200


def test_CCMP_delete_conference_not_exist():
    """CCMP: Delete a conference hat does not exist"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_NOT_EXIST)
        expectedResult = getFileContentAsString(path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_NOT_EXIST)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResult)
        assert response.status_code == 404


def test_CCMP_delete_conference_no_userid():
    """CCMP: Delete a conference without userId parameter"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_NO_USERID)
        expectedResult = getFileContentAsString(path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_NO_USERID)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResult)
        assert response.status_code == 400


def test_CCMP_delete_conference_no_confid():
    """CCMP: Delete a conference without confId parameter"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_NO_CONFID)
        expectedResult = getFileContentAsString(path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_NO_CONFID)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResult)
        assert response.status_code == 400


def test_CCMP_delete_conference_not_allowed():
    """CCMP: Delete a conference but the user is not allowed to perform this action"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_DELETE_CONFERENCE_NOT_ALLOWED)
        expectedResult = getFileContentAsString(path + PATH_CCMP_RESPONSE_DELETE_CONFERENCE_NOT_ALLOWED)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResult)
        assert response.status_code == 426
