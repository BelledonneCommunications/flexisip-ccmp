# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import os
from test.utils import get_valid_token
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


def test_JSON_delete_conference_user(app_without_auth):
    """JSON: Delete a conference user"""
    with TestClient(app_without_auth) as client:
        confID = "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
        userID = "xcon-userid:test_ccmp_bob@sip.linphone.org"
        response = client.delete(
            f"/json/conf/{confID}/user/{userID}", headers=VALID_HEADER
        )
        assert response.status_code == 200
