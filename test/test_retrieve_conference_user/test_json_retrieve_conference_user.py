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
PATH_JSON_RESPONSE_RETRIEVE_CONFERENCE_USER_HIMSELF = (
    "/test_files/json/response/success_retrieve_conference_user_himself.json"
)
PATH_JSON_RESPONSE_RETRIEVE_CONFERENCE_USER_HIMSELF_CONFERENCE_IN_PAST = (
    "/test_files/json/response/success_retrieve_conference_user_himself_conference_in_past.json"
)
PATH_JSON_RESPONSE_RETRIEVE_CONFERENCE_USER_OTHER = (
    "/test_files/json/response/success_retrieve_conference_user_other.json"
)
PATH_JSON_RESPONSE_RETRIEVE_CONFERENCE_USER_OTHER_CONFERENCE_IN_PAST = (
    "/test_files/json/response/success_retrieve_conference_user_other_conference_in_past.json"
)


# --- Himself


def test_JSON_retrieve_conference_user_himself():
    """JSON: Retieve a conference user himself"""
    with TestClient(app) as client:
        confID = "xcon:A9cXd4VLx9hLYKaQ-PaZquvWSbPkICYIo2aHH9jpflGzXM3Um3ZWKS1~jqa7yLaA@sip.linphone.org"
        userID = "xcon-userid:ajorgensen_test_01@sip.linphone.org"
        expectedResponseBody = getFileContentAsJSONDict(path + PATH_JSON_RESPONSE_RETRIEVE_CONFERENCE_USER_HIMSELF)
        response = client.get(f"/json/conf/{confID}/user/{userID}", headers=VALID_HEADER)
        assert response.json() == expectedResponseBody
        assert response.status_code == 200


def test_JSON_retrieve_conference_user_himself_conference_in_past():
    """JSON: Retieve a conference user himself in a past conference"""
    with TestClient(app) as client:
        confID = "xcon:Un9E5~l6oaqj5TdHme_WGLdjG8eXLEg08l45vGvsWEi-.fukEM~WQo6f07H02V4T@sip.linphone.org"
        userID = "xcon-userid:ajorgensen_test_01@sip.linphone.org"
        expectedResponseBody = getFileContentAsJSONDict(
            path + PATH_JSON_RESPONSE_RETRIEVE_CONFERENCE_USER_HIMSELF_CONFERENCE_IN_PAST
        )
        response = client.get(f"/json/conf/{confID}/user/{userID}", headers=VALID_HEADER)
        assert response.json() == expectedResponseBody
        assert response.status_code == 200


# --- Other


def test_JSON_retrieve_conference_user_other():
    """JSON: Retieve a conference user other"""
    with TestClient(app) as client:
        confID = "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
        userID = "xcon-userid:test_ccmp_alice@sip.linphone.org"
        expectedResponseBody = getFileContentAsJSONDict(path + PATH_JSON_RESPONSE_RETRIEVE_CONFERENCE_USER_OTHER)
        response = client.get(f"/json/conf/{confID}/user/{userID}", headers=VALID_HEADER)
        assert response.json() == expectedResponseBody
        assert response.status_code == 200


def test_JSON_retrieve_conference_user_other_conference_in_past():
    """JSON: Retieve a conference user other in a past conference"""
    with TestClient(app) as client:
        confID = "xcon:Un9E5~l6oaqj5TdHme_WGLdjG8eXLEg08l45vGvsWEi-.fukEM~WQo6f07H02V4T@sip.linphone.org"
        userID = "xcon-userid:test_ccmp_02@sip.linphone.org"
        expectedResponseBody = getFileContentAsJSONDict(
            path + PATH_JSON_RESPONSE_RETRIEVE_CONFERENCE_USER_OTHER_CONFERENCE_IN_PAST
        )
        response = client.get(f"/json/conf/{confID}/user/{userID}", headers=VALID_HEADER)
        assert response.json() == expectedResponseBody
        assert response.status_code == 200
