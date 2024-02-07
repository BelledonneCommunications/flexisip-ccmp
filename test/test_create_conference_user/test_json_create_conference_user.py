# Copyright (C) 2010-2024 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import os
from flexisipccmp.main import app
from fastapi.testclient import TestClient
from test.utils import getFileContentAsJSONDict, getValidToken


path = os.path.dirname(os.path.abspath(__file__))

VALID_TOKEN = getValidToken()

VALID_HEADER = {
    "Authorization": f"Bearer {VALID_TOKEN}",
    "Content-type": "application/json",
    "confUserID": "xcon-userid:ajorgensen_test_01@sip.linphone.org",
}

# --- File Path
# JSON Request
PATH_JSON_REQUEST_CREATE_CONFERENCE_USER_OTHER = "/test_files/json/request/create_conference_user_other.json"
# JSON Response


def test_JSON_create_conference_user():
    """JSON: Create a conference user"""
    with TestClient(app) as client:
        confID = "xcon:0ZnIEx4x_ri.AEPbWodTLlWZoGD~SVfMfUcsEeFQT5~RU63uyBiuUORAwXngfB2Q@sip.linphone.org"
        requestBody = getFileContentAsJSONDict(path + PATH_JSON_REQUEST_CREATE_CONFERENCE_USER_OTHER)
        response = client.put(f"/json/conf/{confID}/user", headers=VALID_HEADER, json=requestBody)
        assert response.status_code == 200
