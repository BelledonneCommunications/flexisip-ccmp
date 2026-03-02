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
PATH_JSON_RESPONSE_RETRIEVE_CONFERENCE_LIST_NO_FILTER = (
    "/test_files/json/response/success_retrieve_conference_list_no_filter.json"
)


def test_JSON_retrieve_conference_list_no_filter(app_without_auth):
    """JSON: Retieve the conference list without filter"""
    with TestClient(app_without_auth) as client:
        expectedResponseBody = get_file_content_as_json_dict(
            path + PATH_JSON_RESPONSE_RETRIEVE_CONFERENCE_LIST_NO_FILTER
        )
        response = client.get(f"/json/confs", headers=VALID_HEADER)
        assert response.json() == expectedResponseBody
        assert response.status_code == 200
