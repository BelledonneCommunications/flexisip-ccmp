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
# JSON Request
PATH_JSON_REQUEST_UPADTE_CONFERENCE_USER_LIST = (
    "/test_files/json/request/update_conference_user_list.json"
)
# JSON Response
PATH_JSON_RESPONSE_RETRIEVE_CONFERENCE_USER_LIST = (
    "/test_files/json/response/success_retrieve_conference_user_list.json"
)


# --------------------------
# --- RETRIEVE OPERATION ---
# --------------------------


def test_JSON_retrieve_conference_user_list(app_without_auth):
    """JSON: Retrieve a conference user list"""
    with TestClient(app_without_auth) as client:
        confID = "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
        expectedResponseBody = get_file_content_as_json_dict(
            path + PATH_JSON_RESPONSE_RETRIEVE_CONFERENCE_USER_LIST
        )
        response = client.get(f"/json/conf/{confID}/users", headers=VALID_HEADER)
        assert response.status_code == 200
        assert response.json() == expectedResponseBody


# --------------------------
# ---- UPDATE OPERATION ----
# --------------------------


def test_JSON_update_conference_user_list(app_without_auth):
    """JSON: Retrieve a conference user list"""
    with TestClient(app_without_auth) as client:
        confID = "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
        requestBody = get_file_content_as_json_dict(
            path + PATH_JSON_REQUEST_UPADTE_CONFERENCE_USER_LIST
        )
        response = client.patch(
            f"/json/conf/{confID}/users", headers=VALID_HEADER, json=requestBody
        )
        assert response.status_code == 200
