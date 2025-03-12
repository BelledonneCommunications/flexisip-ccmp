# Copyright (C) 2010-2024 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import os
from fastapi.testclient import TestClient
from flexisipccmp.main import app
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
PATH_JSON_RESPONSE_NO_CONTENT_TYPE = "/test_files/json/response/error_content_type_json.json"
PATH_JSON_RESPONSE_BAD_CONTENT_TYPE = "/test_files/response/error_content_type_missing.json"
PATH_JSON_RESPONSE_SIP_IDENTITY_NOT_MATCH_CONFUSERID = (
    "/test_files/json/response/error_sip_identity_not_match_confUserID.json"
)


# def test_JSON_no_content_type():
#     """Check JSON request when content-type header is missing"""
#     with TestClient(app) as client:
#         confID = "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
#         expectedResponseBody = getFileContentAsJSONDict(path + PATH_JSON_RESPONSE_NO_CONTENT_TYPE)

#         headers = {**VALID_HEADER, "Content-type": ""}

#         response = client.get(f"/json/conf/{confID}", headers=headers)

#         assert response.text == expectedResponseBody
#         assert response.status_code == 422


# def test_JSON_bad_content_type():
#     """Check JSON request when content-type header is incorrect"""
#     with TestClient(app) as client:
#         confID = "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
#         expectedResponseBody = getFileContentAsJSONDict(path + PATH_JSON_RESPONSE_BAD_CONTENT_TYPE)

#         headers = {
#             **VALID_HEADER,
#             "Content-type": "application/xml",
#         }

#         response = client.get(f"/json/conf/{confID}", headers=headers)

#         assert response.json() == expectedResponseBody
#         assert response.status_code == 400


def test_JSON_sip_identity_does_not_match_confUserID():
    """JSON : sip identity of the token does not match with with the confUserID"""
    with TestClient(app) as client:
        confID = "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
        expectedResponseBody = getFileContentAsJSONDict(path + PATH_JSON_RESPONSE_SIP_IDENTITY_NOT_MATCH_CONFUSERID)
        headers = {
            **VALID_HEADER,
            "confUserID": "xcon-userid:not_match@sip.linphone.org",
        }

        response = client.get(f"/json/conf/{confID}", headers=headers)

        assert response.json() == expectedResponseBody
        assert response.status_code == 400
