# Copyright (C) 2010-2024 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import os
from flexisipccmp.main import app
from fastapi.testclient import TestClient
from test.utils import getValidToken


path = os.path.dirname(os.path.abspath(__file__))

VALID_TOKEN = getValidToken()

VALID_HEADER = {
    "Authorization": f"Bearer {VALID_TOKEN}",
    "Content-type": "application/json",
    "confUserID": "xcon-userid:ajorgensen_test_01@sip.linphone.org",
}

# --- File Path
# JSON Request
# JSON Response


def test_JSON_delete_conference():
    """JSON: Delete a conference"""
    with TestClient(app) as client:
        confID = "xcon:pr_fUhLtYFqooaVy4..6xl0eZDIJV52XZR4c0mUvOh8sYWjb3d9mYook7Dohdl5G@sip.linphone.org"
        response = client.delete(f"/json/conf/{confID}", headers=VALID_HEADER)
        assert response.status_code == 200
