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


def test_JSON_delete_conference(app_without_auth):
    """JSON: Delete a conference"""
    with TestClient(app_without_auth) as client:
        confID = "xcon:pr_fUhLtYFqooaVy4..6xl0eZDIJV52XZR4c0mUvOh8sYWjb3d9mYook7Dohdl5G@sip.linphone.org"
        response = client.delete(f"/json/conf/{confID}", headers=VALID_HEADER)
        assert response.status_code == 200
