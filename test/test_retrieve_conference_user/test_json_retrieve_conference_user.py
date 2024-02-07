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
        confID = "xcon:oH1p_WnulPNBv4T4_Ts3gRU9mzOI_a3wbXBDUM8N1FCEyRcqcJ2pj2Bjabf_h4CV@sip.linphone.org"
        userID = "xcon-userid:ajorgensen_test_01@sip.linphone.org"
        expectedResponseBody = getFileContentAsJSONDict(path + PATH_JSON_RESPONSE_RETRIEVE_CONFERENCE_USER_HIMSELF)
        response = client.get(f"/json/conf/{confID}/user/{userID}", headers=VALID_HEADER)
        assert response.json() == expectedResponseBody
        assert response.status_code == 200


def test_JSON_retrieve_conference_user_himself_conference_in_past():
    """JSON: Retieve a conference user himself in a past conference"""
    with TestClient(app) as client:
        confID = "xcon:eoFFNgzH~u_vZbE-6eFVLiMi4OpzdVn7VYgVQ~xjk-SIeSN1elJy._5zDNaW~u-n@sip.linphone.org"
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
        confID = "xcon:tYs61zzvw8RFfcLDb90tk.1PhlxWZA8rebG3~M9ak.q5EODeW9j_7NVCCs2CZ4N4@sip.linphone.org"
        userID = "xcon-userid:test_ccmp_alice@sip.linphone.org"
        expectedResponseBody = getFileContentAsJSONDict(path + PATH_JSON_RESPONSE_RETRIEVE_CONFERENCE_USER_OTHER)
        response = client.get(f"/json/conf/{confID}/user/{userID}", headers=VALID_HEADER)
        assert response.json() == expectedResponseBody
        assert response.status_code == 200


def test_JSON_retrieve_conference_user_other_conference_in_past():
    """JSON: Retieve a conference user other in a past conference"""
    with TestClient(app) as client:
        confID = "xcon:eoFFNgzH~u_vZbE-6eFVLiMi4OpzdVn7VYgVQ~xjk-SIeSN1elJy._5zDNaW~u-n@sip.linphone.org"
        userID = "xcon-userid:test_ccmp_02@sip.linphone.org"
        expectedResponseBody = getFileContentAsJSONDict(
            path + PATH_JSON_RESPONSE_RETRIEVE_CONFERENCE_USER_OTHER_CONFERENCE_IN_PAST
        )
        response = client.get(f"/json/conf/{confID}/user/{userID}", headers=VALID_HEADER)
        assert response.json() == expectedResponseBody
        assert response.status_code == 200
