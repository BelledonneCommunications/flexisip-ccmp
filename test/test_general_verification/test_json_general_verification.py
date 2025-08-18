# Copyright (C) 2010-2025 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import os
from test.utils import get_valid_token
from test.dependency import app_without_auth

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
PATH_JSON_RESPONSE_NO_CONTENT_TYPE = (
    "/test_files/json/response/error_content_type_json.json"
)
PATH_JSON_RESPONSE_BAD_CONTENT_TYPE = (
    "/test_files/response/error_content_type_missing.json"
)


# def test_JSON_no_content_type(app_without_auth):
#     """Check JSON request when content-type header is missing"""
#     with TestClient(app_without_auth) as client:
#         confID = "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
#         expectedResponseBody = get_file_content_as_json_dict(path + PATH_JSON_RESPONSE_NO_CONTENT_TYPE)

#         headers = {**VALID_HEADER, "Content-type": ""}

#         response = client.get(f"/json/conf/{confID}", headers=headers)

#         assert response.text == expectedResponseBody
#         assert response.status_code == 422


# def test_JSON_bad_content_type(app_without_auth):
#     """Check JSON request when content-type header is incorrect"""
#     with TestClient(app_without_auth) as client:
#         confID = "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
#         expectedResponseBody = get_file_content_as_json_dict(path + PATH_JSON_RESPONSE_BAD_CONTENT_TYPE)

#         headers = {
#             **VALID_HEADER,
#             "Content-type": "application/xml",
#         }

#         response = client.get(f"/json/conf/{confID}", headers=headers)

#         assert response.json() == expectedResponseBody
#         assert response.status_code == 400
