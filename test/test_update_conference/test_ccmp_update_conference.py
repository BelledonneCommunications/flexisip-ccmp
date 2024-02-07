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
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_CHANGE_TITLE = "/test_files/ccmp/request/update_conference_change_title.xml"
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_REMOVE_TITLE = "/test_files/ccmp/request/update_conference_remove_title.xml"
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_CHANGE_DESCRIPTION = (
    "/test_files/ccmp/request/update_conference_change_description.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_REMOVE_DESCRIPTION = (
    "/test_files/ccmp/request/update_conference_remove_description.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_CHANGE_SIP_URI = "/test_files/ccmp/request/update_conference_change_sip_uri.xml"
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_REMOVE_SIP_URI = "/test_files/ccmp/request/update_conference_remove_sip_uri.xml"
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_CHANGE_TIME = "/test_files/ccmp/request/update_conference_change_time.xml"
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_REMOVE_TIME = "/test_files/ccmp/request/update_conference_remove_time.xml"
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_CHANGE_TIME_IN_PAST = (
    "/test_files/ccmp/request/update_conference_change_time_past.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_CHANGE_TIME_END_BEFORE_BEGIN = (
    "/test_files/ccmp/request/update_conference_change_time_end_before_begin.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_CHANGE_TIME_INVALID_TIMEFORMAT = (
    "/test_files/ccmp/request/update_conference_change_time_invalid_timeformat.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_CHANGE_USERS = "/test_files/ccmp/request/update_conference_change_users.xml"
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_NO_MODIFICATION = "/test_files/ccmp/request/update_conference_no_modification.xml"
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_MULTIPLE_CHANGES = "/test_files/ccmp/request/update_conference_multiple_changes.xml"
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_NOT_EXIST = "/test_files/ccmp/request/update_conference_not_exist.xml"
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_CONFID_NOT_MATCH_ENTITY = (
    "/test_files/ccmp/request/update_conference_confid_not_match_entity.xml"
)
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_NO_CONFID = "/test_files/ccmp/request/update_conference_no_confid.xml"
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_NO_USERID = "/test_files/ccmp/request/update_conference_no_userid.xml"
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_NO_CONFINFO = "/test_files/ccmp/request/update_conference_no_confinfo.xml"
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_IN_THE_PAST = "/test_files/ccmp/request/update_conference_in_past.xml"
PATH_CCMP_REQUEST_UPDATE_CONFERENCE_NOT_ALLOWED = "/test_files/ccmp/request/update_conference_not_allowed.xml"

# XML Response
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_CHANGE_TITLE = (
    "/test_files/ccmp/response/success_update_conference_change_title.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_REMOVE_TITLE = "/test_files/ccmp/response/error_update_conference_remove_title.xml"
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_CHANGE_SIP_URI = (
    "/test_files/ccmp/response/error_update_conference_change_sip_uri.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_REMOVE_SIP_URI = (
    "/test_files/ccmp/response/error_update_conference_remove_sip_uri.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_CHANGE_DESCRIPTION = (
    "/test_files/ccmp/response/success_update_conference_change_description.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_REMOVE_DESCRIPTION = (
    "/test_files/ccmp/response/success_update_conference_remove_description.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_CHANGE_TIME = "/test_files/ccmp/response/success_update_conference_change_time.xml"
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_REMOVE_TIME = "/test_files/ccmp/response/error_update_conference_remove_time.xml"
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_CHANGE_TIME_IN_PAST = (
    "/test_files/ccmp/response/success_update_conference_change_time_past.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_CHANGE_TIME_END_BEFORE_BEGIN = (
    "/test_files/ccmp/response/error_update_conference_change_time_end_before_begin.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_CHANGE_TIME_INVALID_TIMEFORMAT = (
    "/test_files/ccmp/response/error_update_conference_change_time_invalid_timeformat.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_CHANGE_USERS = (
    "/test_files/ccmp/response/success_update_conference_change_users.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_NO_MODIFICATION = (
    "/test_files/ccmp/response/success_update_conference_no_modification.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_MULTIPLE_CHANGES = (
    "/test_files/ccmp/response/success_update_conference_multiple_changes.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_NOT_EXIST = "/test_files/ccmp/response/error_update_conference_not_exist.xml"
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_CONFID_NOT_MATCH_ENTITY = (
    "/test_files/ccmp/response/error_update_conference_confid_not_match_entity.xml"
)
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_NO_CONFID = "/test_files/ccmp/response/error_update_conference_no_confid.xml"
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_NO_USERID = "/test_files/ccmp/response/error_update_conference_no_userid.xml"
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_NO_CONFINFO = "/test_files/ccmp/response/error_update_conference_no_confinfo.xml"
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_IN_THE_PAST = "/test_files/ccmp/response/success_update_conference_in_past.xml"
PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_NOT_ALLOWED = "/test_files/ccmp/response/error_update_conference_not_allowed.xml"


def test_CCMP_update_conference_change_title():
    """CCMP: Update a conference change the title"""
    with TestClient(app) as client:
        # Replace it in the delete ccmp request / response
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_CHANGE_TITLE)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_CHANGE_TITLE)
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 200


def test_CCMP_update_conference_remove_title():
    """CCMP: Update a conference remove the title"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_REMOVE_TITLE)
        expectedResult = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_REMOVE_TITLE)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResult)
        assert response.status_code == 400


def test_CCMP_update_conference_change_description():
    """CCMP: Update a conference change the description"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_CHANGE_DESCRIPTION)
        expectedResult = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_CHANGE_DESCRIPTION)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResult)
        assert response.status_code == 200


def test_CCMP_update_conference_remove_description():
    """CCMP: Update a conference remove the description"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_REMOVE_DESCRIPTION)
        expectedResult = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_REMOVE_DESCRIPTION)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResult)
        assert response.status_code == 200


def test_CCMP_update_sip_uri():
    """CCMP: Update a conference change the SIP URI"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_CHANGE_SIP_URI)
        expectedResult = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_CHANGE_SIP_URI)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResult)
        assert response.status_code == 400


def test_CCMP_remove_sip_uri():
    """CCMP: Update a conference remove the SIP URI"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_REMOVE_SIP_URI)
        expectedResult = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_REMOVE_SIP_URI)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResult)
        assert response.status_code == 400


def test_CCMP_update_conference_change_time():
    """CCMP: Update a conference change the start and end time"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_CHANGE_TIME)
        expectedResult = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_CHANGE_TIME)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResult)
        assert response.status_code == 200


def test_CCMP_update_conference_remove_time():
    """CCMP: Update a conference change the start and end time"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_REMOVE_TIME)
        expectedResult = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_REMOVE_TIME)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResult)
        assert response.status_code == 400


def test_CCMP_update_conference_time_in_past():
    """CCMP: Update a conference change the start and end time in the past"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_CHANGE_TIME_IN_PAST)
        expectedResult = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_CHANGE_TIME_IN_PAST)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResult)
        assert response.status_code == 200


def test_CCMP_update_conference_time_end_before_begin():
    """CCMP: Update a conference change the start and end time but end is before start"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_CHANGE_TIME_END_BEFORE_BEGIN)
        expectedResult = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_CHANGE_TIME_END_BEFORE_BEGIN
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResult)
        assert response.status_code == 400


def test_CCMP_update_conference_time_timeformat_invalid():
    """CCMP: Update a conference change the start and end time but format is invalid"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_CHANGE_TIME_INVALID_TIMEFORMAT)
        expectedResult = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_CHANGE_TIME_INVALID_TIMEFORMAT
        )
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResult)
        assert response.status_code == 400


def test_CCMP_update_conference_change_users():
    """CCMP: Update a conference change the users with the bad request"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_CHANGE_USERS)
        expectedResult = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_CHANGE_USERS)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResult)
        assert response.status_code == 200


def test_CCMP_update_conference_no_modification():
    """CCMP: Update a conference without modification"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_NO_MODIFICATION)
        expectedResult = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_NO_MODIFICATION)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResult)
        assert response.status_code == 200


def test_CCMP_update_conference_multiple_changes():
    """CCMP: Update a conference with multiple changes at the same time"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_MULTIPLE_CHANGES)
        expectedResult = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_MULTIPLE_CHANGES)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResult)
        assert response.status_code == 200


def test_CCMP_update_conference_does_not_exist():
    """CCMP: Update a conference that does not exist"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_NOT_EXIST)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_NOT_EXIST)
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 404


def test_CCMP_update_conference_confid_not_match_entity():
    """CCMP: Update a conference but no confId is not the same as entity in confInfo"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_CONFID_NOT_MATCH_ENTITY)
        expectedResponseBody = getFileContentAsString(
            path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_CONFID_NOT_MATCH_ENTITY
        )
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_update_conference_no_confid():
    """CCMP: Update a conference but no confId has been passed"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_NO_CONFID)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_NO_CONFID)
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_update_conference_no_userid():
    """CCMP: Update a conference but no userId has been passed"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_NO_USERID)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_NO_USERID)
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_update_conference_no_confinfo():
    """CCMP: Update a conference the confInfo parameter is missing"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_NO_CONFINFO)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_NO_CONFINFO)
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_update_conference_in_the_past():
    """CCMP: Update a conference that is in the past"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_IN_THE_PAST)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_IN_THE_PAST)
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 200


def test_CCMP_update_conference_not_allowed():
    """CCMP: Update a conference but user is not allowed to perform this action"""
    with TestClient(app) as client:
        deleteRequestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_UPDATE_CONFERENCE_NOT_ALLOWED)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_UPDATE_CONFERENCE_NOT_ALLOWED)
        # Test the delete request
        response = client.post("/xml", headers=VALID_HEADER, content=deleteRequestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 426
