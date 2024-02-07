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
PATH_JSON_REQUEST_CREATE_CONFERENCE_CLONNING_IMPLICIT_MAX_FIELDS = (
    "/test_files/json/request/create_conference_clonning_implicit_max_fields.json"
)
# JSON Response


def test_JSON_create_conference_implicit_with_all_fields():
    """JSON: Create a conference with all fields"""
    with TestClient(app) as client:
        requestBody = getFileContentAsJSONDict(path + PATH_JSON_REQUEST_CREATE_CONFERENCE_CLONNING_IMPLICIT_MAX_FIELDS)
        response = client.put("/json/conf", headers=VALID_HEADER, json=requestBody)
        assert response.status_code == 200
