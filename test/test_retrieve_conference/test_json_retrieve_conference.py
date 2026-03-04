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
# JSON Response
PATH_JSON_RESPONSE_RETRIEVE_CONFERENCE_FUTUR = (
    "/test_files/json/response/success_retrieve_conference_futur.json"
)


def test_JSON_retrieve_conference(app_without_auth):
    """JSON: Retrieve a conference"""
    with TestClient(app_without_auth) as client:
        confID = "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
        expectedResponseBody = get_file_content_as_json_dict(
            path + PATH_JSON_RESPONSE_RETRIEVE_CONFERENCE_FUTUR
        )
        response = client.get(f"/json/conf/{confID}", headers=VALID_HEADER)
        assert response.json() == expectedResponseBody
        assert response.status_code == 200
