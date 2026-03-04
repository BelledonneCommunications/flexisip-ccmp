# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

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
PATH_JSON_REQUEST_CREATE_CONFERENCE_USER_OTHER = (
    "/test_files/json/request/create_conference_user_other.json"
)
# JSON Response


def test_JSON_create_conference_user(app_without_auth):
    """JSON: Create a conference user"""
    with TestClient(app_without_auth) as client:
        confID = "xcon:pr_fUhLtYFqooaVy4..6xl0eZDIJV52XZR4c0mUvOh8sYWjb3d9mYook7Dohdl5G@sip.linphone.org"
        requestBody = get_file_content_as_json_dict(
            path + PATH_JSON_REQUEST_CREATE_CONFERENCE_USER_OTHER
        )
        response = client.put(
            f"/json/conf/{confID}/user", headers=VALID_HEADER, json=requestBody
        )
        assert response.status_code == 200
