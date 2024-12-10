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
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_UNEXISTING = "/test_files/ccmp/request/retrieve_conference_unexisting.xml"
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_NOT_ALLOWED = "/test_files/ccmp/request/retrieve_conference_not_allowed.xml"
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_PAST = "/test_files/ccmp/request/retrieve_conference_past.xml"
PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_FUTUR = "/test_files/ccmp/request/retrieve_conference_futur.xml"
# XML Response
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_UNEXISTING = "/test_files/ccmp/response/error_retrieve_conference_unexisting.xml"
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_NOT_ALLOWED = (
    "/test_files/ccmp/response/error_retrieve_conference_not_allowed.xml"
)
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_PAST = "/test_files/ccmp/response/success_retrieve_conference_past.xml"
PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_FUTUR = "/test_files/ccmp/response/success_retrieve_conference_futur.xml"


def test_CCMP_retrieve_conference_unexisting():
    """CCMP: Retrieve a conference that does not exist"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_UNEXISTING)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_UNEXISTING)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 404


def test_CCMP_retrieve_conference_not_allowed():
    """CCMP: Retrieve a conference not user is not allowed"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_NOT_ALLOWED)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_NOT_ALLOWED)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 426


def test_CCMP_retrieve_conference_past():
    """CCMP: Retrieve a conference that is in the past"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_PAST)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_PAST)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 200

def test_CCMP_retrieve_conference_futur():
    """CCMP: Retrieve a conference that is in the futur"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_RETRIEVE_CONFERENCE_FUTUR)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_RETRIEVE_CONFERENCE_FUTUR)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)

        assert response.status_code == 200
