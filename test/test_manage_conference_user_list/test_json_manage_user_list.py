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
PATH_JSON_REQUEST_UPADTE_CONFERENCE_USER_LIST = "/test_files/json/request/update_conference_user_list.json"
# JSON Response
PATH_JSON_RESPONSE_RETRIEVE_CONFERENCE_USER_LIST = (
    "/test_files/json/response/success_retrieve_conference_user_list.json"
)


# --------------------------
# --- RETRIEVE OPERATION ---
# --------------------------


def test_JSON_retrieve_conference_user_list():
    """JSON: Retrieve a conference user list"""
    with TestClient(app) as client:
        confID = "xcon:tYs61zzvw8RFfcLDb90tk.1PhlxWZA8rebG3~M9ak.q5EODeW9j_7NVCCs2CZ4N4@sip.linphone.org"
        expectedResponseBody = getFileContentAsJSONDict(path + PATH_JSON_RESPONSE_RETRIEVE_CONFERENCE_USER_LIST)
        response = client.get(f"/json/conf/{confID}/users", headers=VALID_HEADER)
        assert response.status_code == 200
        assert response.json() == expectedResponseBody


# --------------------------
# ---- UPDATE OPERATION ----
# --------------------------


def test_JSON_update_conference_user_list():
    """JSON: Retrieve a conference user list"""
    with TestClient(app) as client:
        confID = "xcon:tYs61zzvw8RFfcLDb90tk.1PhlxWZA8rebG3~M9ak.q5EODeW9j_7NVCCs2CZ4N4@sip.linphone.org"
        requestBody = getFileContentAsJSONDict(path + PATH_JSON_REQUEST_UPADTE_CONFERENCE_USER_LIST)
        response = client.patch(f"/json/conf/{confID}/users", headers=VALID_HEADER, json=requestBody)
        assert response.status_code == 200
