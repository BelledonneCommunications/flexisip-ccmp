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
# JSON Response
PATH_JSON_RESPONSE_RETRIEVE_CONFERENCE_LIST_NO_FILTER = (
    "/test_files/json/response/success_retrieve_conference_list_no_filter.json"
)


def test_JSON_retrieve_conference_list_no_filter():
    """JSON: Retieve the conference list without filter"""
    with TestClient(app) as client:
        expectedResponseBody = getFileContentAsJSONDict(path + PATH_JSON_RESPONSE_RETRIEVE_CONFERENCE_LIST_NO_FILTER)
        response = client.get(f"/json/confs", headers=VALID_HEADER)
        assert response.json() == expectedResponseBody
        assert response.status_code == 200
