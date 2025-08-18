# Copyright (C) 2010-2025 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import os
from test.utils import get_file_content_as_json_dict, get_valid_token
from test.dependency import app_without_auth
from fastapi.testclient import TestClient


path = os.path.dirname(os.path.abspath(__file__))

VALID_TOKEN = get_valid_token()

VALID_HEADER = {
    "Authorization": f"Bearer {VALID_TOKEN}",
    "Content-type": "application/json",
    "confUserID": "xcon-userid:ajorgensen_test_01@sip.linphone.org",
}

# --- File Path
PATH_JSON_REQUEST_UPDATE_CONFERENCE_CHANGE_TITLE = (
    "/test_files/json/request/update_conference_change_title.json"
)
PATH_JSON_REQUEST_UPDATE_CONFERENCE_CHANGE_DESCRIPTION = (
    "/test_files/json/request/update_conference_change_description.json"
)
PATH_JSON_REQUEST_UPDATE_CONFERENCE_REMOVE_DESCRIPTION = (
    "/test_files/json/request/update_conference_remove_description.json"
)
PATH_JSON_REQUEST_UPDATE_CONFERENCE_CHANGE_TIME = (
    "/test_files/json/request/update_conference_change_time.json"
)
PATH_JSON_REQUEST_UPDATE_CONFERENCE_CHANGE_USERS = (
    "/test_files/json/request/update_conference_change_users.json"
)
PATH_JSON_REQUEST_UPDATE_CONFERENCE_MULTIPLE_CHANGE = (
    "/test_files/json/request/update_conference_multiple_change.json"
)
# JSON Request
# JSON Response
PATH_JSON_RESPONSE_UPDATE_CONFERENCE_CHANGE_TITLE = (
    "/test_files/json/response/success_update_conference_change_title.json"
)
PATH_JSON_RESPONSE_UPDATE_CONFERENCE_CHANGE_DESCRIPTION = (
    "/test_files/json/response/success_update_conference_change_description.json"
)
PATH_JSON_RESPONSE_UPDATE_CONFERENCE_REMOVE_DESCRIPTION = (
    "/test_files/json/response/success_update_conference_remove_description.json"
)
PATH_JSON_RESPONSE_UPDATE_CONFERENCE_CHANGE_TIME = (
    "/test_files/json/response/success_update_conference_change_time.json"
)
PATH_JSON_RESPONSE_UPDATE_CONFERENCE_CHANGE_USERS = (
    "/test_files/json/response/success_update_conference_change_users.json"
)
PATH_JSON_RESPONSE_UPDATE_CONFERENCE_MULTIPLE_CHANGE = (
    "/test_files/json/response/success_update_conference_multiple_change.json"
)


def test_JSON_update_conference_change_title(app_without_auth):
    """JSON: Update the conference by changing title"""
    with TestClient(app_without_auth) as client:
        confID = "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
        requestBody = get_file_content_as_json_dict(
            path + PATH_JSON_REQUEST_UPDATE_CONFERENCE_CHANGE_TITLE
        )
        expectedResponseBody = get_file_content_as_json_dict(
            path + PATH_JSON_RESPONSE_UPDATE_CONFERENCE_CHANGE_TITLE
        )
        response = client.patch(
            f"/json/conf/{confID}", headers=VALID_HEADER, json=requestBody
        )
        assert response.json() == expectedResponseBody
        assert response.status_code == 200


def test_JSON_update_conference_change_description(app_without_auth):
    """JSON: Update the conference by changing description"""
    with TestClient(app_without_auth) as client:
        confID = "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
        requestBody = get_file_content_as_json_dict(
            path + PATH_JSON_REQUEST_UPDATE_CONFERENCE_CHANGE_DESCRIPTION
        )
        expectedResponseBody = get_file_content_as_json_dict(
            path + PATH_JSON_RESPONSE_UPDATE_CONFERENCE_CHANGE_DESCRIPTION
        )
        response = client.patch(
            f"/json/conf/{confID}", headers=VALID_HEADER, json=requestBody
        )
        assert response.json() == expectedResponseBody


def test_JSON_update_conference_remove_description(app_without_auth):
    """JSON: Update the conference by removing description"""
    with TestClient(app_without_auth) as client:
        confID = "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
        requestBody = get_file_content_as_json_dict(
            path + PATH_JSON_REQUEST_UPDATE_CONFERENCE_REMOVE_DESCRIPTION
        )
        expectedResponseBody = get_file_content_as_json_dict(
            path + PATH_JSON_RESPONSE_UPDATE_CONFERENCE_REMOVE_DESCRIPTION
        )
        response = client.patch(
            f"/json/conf/{confID}", headers=VALID_HEADER, json=requestBody
        )
        assert response.json() == expectedResponseBody


def test_JSON_update_conference_change_time(app_without_auth):
    """JSON: Update the conference by changing time"""
    with TestClient(app_without_auth) as client:
        confID = "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
        requestBody = get_file_content_as_json_dict(
            path + PATH_JSON_REQUEST_UPDATE_CONFERENCE_CHANGE_TIME
        )
        expectedResponseBody = get_file_content_as_json_dict(
            path + PATH_JSON_RESPONSE_UPDATE_CONFERENCE_CHANGE_TIME
        )
        response = client.patch(
            f"/json/conf/{confID}", headers=VALID_HEADER, json=requestBody
        )
        assert response.json() == expectedResponseBody


def test_JSON_update_conference_change_users(app_without_auth):
    """JSON: Update the conference by changing users"""
    with TestClient(app_without_auth) as client:
        confID = "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
        requestBody = get_file_content_as_json_dict(
            path + PATH_JSON_REQUEST_UPDATE_CONFERENCE_CHANGE_USERS
        )
        expectedResponseBody = get_file_content_as_json_dict(
            path + PATH_JSON_RESPONSE_UPDATE_CONFERENCE_CHANGE_USERS
        )
        response = client.patch(
            f"/json/conf/{confID}", headers=VALID_HEADER, json=requestBody
        )
        assert response.json() == expectedResponseBody


def test_JSON_update_conference_multiple_change(app_without_auth):
    """JSON: Update the conference by applying multiple change"""
    with TestClient(app_without_auth) as client:
        confID = "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
        requestBody = get_file_content_as_json_dict(
            path + PATH_JSON_REQUEST_UPDATE_CONFERENCE_MULTIPLE_CHANGE
        )
        expectedResponseBody = get_file_content_as_json_dict(
            path + PATH_JSON_RESPONSE_UPDATE_CONFERENCE_MULTIPLE_CHANGE
        )
        response = client.patch(
            f"/json/conf/{confID}", headers=VALID_HEADER, json=requestBody
        )
        assert response.json() == expectedResponseBody
