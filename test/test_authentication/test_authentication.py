# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

from test.utils import (
    compare_two_xml_str,
    get_file_content_as_json_dict,
    get_file_content_as_string,
    get_valid_token,
)
import os
from fastapi.testclient import TestClient
from flexisipccmp.main import app

VALID_TOKEN = get_valid_token()
EXPIRED_TOKEN = "eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUIiwia2lkIiA6ICJjVlBKVldCak1XYkhKd3I5WVgzeDNTZnBHVUlOOGR5UHdIQlJYMTVVYkJJIn0.eyJleHAiOjE3MzAyMTI5MjcsImlhdCI6MTczMDIxMjYyNywianRpIjoiMGQzNzQxNTAtODYzOC00M2RiLThmZDYtZDk0YTdmMDRiMzU5IiwiaXNzIjoiaHR0cHM6Ly9rZXljbG9hay5saW5waG9uZS5vcmc6ODQ0My9yZWFsbXMvYmVsbGVkb25uZS1jb21tdW5pY2F0aW9ucyIsImF1ZCI6ImFjY291bnQiLCJzdWIiOiI2NDU1NDYyNS01ZDgwLTQ4YWYtYmEyOS1iY2FkNmFkMDViZjciLCJ0eXAiOiJCZWFyZXIiLCJhenAiOiJsaW5waG9uZSIsInNlc3Npb25fc3RhdGUiOiJkY2FiNDU1MS00NTVlLTQzMDgtYmIwYS1mZWMzODE2MmU4NTMiLCJhY3IiOiIxIiwiYWxsb3dlZC1vcmlnaW5zIjpbIi8qIl0sInJlYWxtX2FjY2VzcyI6eyJyb2xlcyI6WyJvZmZsaW5lX2FjY2VzcyIsImRlZmF1bHQtcm9sZXMtYmVsbGVkb25uZS1jb21tdW5pY2F0aW9ucyIsInVtYV9hdXRob3JpemF0aW9uIl19LCJyZXNvdXJjZV9hY2Nlc3MiOnsiYWNjb3VudCI6eyJyb2xlcyI6WyJtYW5hZ2UtYWNjb3VudCIsIm1hbmFnZS1hY2NvdW50LWxpbmtzIiwidmlldy1wcm9maWxlIl19fSwic2NvcGUiOiJvcGVuaWQgcHJvZmlsZSBlbWFpbCIsInNpZCI6ImRjYWI0NTUxLTQ1NWUtNDMwOC1iYjBhLWZlYzM4MTYyZTg1MyIsImVtYWlsX3ZlcmlmaWVkIjpmYWxzZSwibmFtZSI6IkFsZXhhbmRyZSBKb3JnZW5zZW4gVGVzdCAwMSIsInNpcF9pZGVudGl0eSI6InNpcDpham9yZ2Vuc2VuX3Rlc3RfMDFAc2lwLmxpbnBob25lLm9yZyIsInByZWZlcnJlZF91c2VybmFtZSI6ImFqb3JnZW5zZW5fdGVzdF8wMSIsImdpdmVuX25hbWUiOiJBbGV4YW5kcmUiLCJmYW1pbHlfbmFtZSI6IkpvcmdlbnNlbiBUZXN0IDAxIiwiZW1haWwiOiJhbGV4YW5kcmUuam9yZ2Vuc2VuLnRlc3QuMDFAYmVsbGVkb25uZS1jb21tdW5pY2F0aW9ucy5jb20ifQ.Fcls54C56LofzEDl7t1oTPGcZ1XIo31sQnKxjYXeWLGwhuAkoxPD5niJqpaq0_VvsMoo3EpU_v0UwR4rwfa-S96rEO9b2rNgjpgZHzKVxtpsBCXWpnlXe3BHUqw-PIJ6D-AaBBd_Y4x7uYgmPnFe4c1B2o6e2ycB9pX4i3TErdrPf9rLQiRiSRUhQG0GBzkBTSlHUHlTrchr3qshQjJJe1TF4DmEEfB2-C4IvUox40LehhSdmwDoHkHiXf4J-vkVhPM0Nv8TPVSpoM9oiCUiT4hBgv-k-7hyn6_jBl5WpUxuLEpFbJbJQtb-KlRw6GgpHiPp0StfED2zIf2UXotovA"
UNVALID_TOKEN = VALID_TOKEN[1:]
AUTHENTICATE_FAILED_MESSAGE = "Authenticate failed"
UNAUTHORIZED = "Unauthorized"
EXPECTED_WWW_AUTHENTICATE_HEADER_TO_FORMAT = 'Bearer realm="belledonne-communications", error="invalid_token", error_description="{description}"'

path = os.path.dirname(os.path.abspath(__file__))

# --- File Path
# XML Request
PATH_XML_REQUEST_OPTION = "/../common/ccmp/request/options.xml"
PATH_CCMP_REQUEST_SIP_IDENTITY_NOT_MATCH_CONFUSERID = (
    "/test_files/ccmp/request/sip_identity_not_match_confUserID.xml"
)
# XML Response
PATH_XML_RESPONSE_OPTION = "/../common/ccmp/response/options.xml"
PATH_XML_RESPONSE_AUTHENTICATE_FAILED = (
    "/test_files/ccmp/response/authenticate_failed.xml"
)
PATH_XML_RESPONSE_TOKEN_EXPIRED = "/test_files/ccmp/response/token_expired.xml"
PATH_XML_INVALID_FORMAT = "/test_files/ccmp/response/invalid_format.xml"
PATH_CCMP_RESPONSE_SIP_IDENTITY_NOT_MATCH_CONFUSERID = (
    "/test_files/ccmp/response/error_sip_identity_not_match_confUserID.xml"
)
# JSON Request
PATH_JSON_REQUEST_CREATE_CONF = "/../common/json/request/create_conf.json"
# JSON Response
PATH_JSON_RESPONSE_RETRIEVE_CONF = "/../common/json/response/retrieve_conf.json"
PATH_JSON_RESPONSE_AUTHENTICATE_FAILED = (
    "/test_files/json/response/authenticate_failed.json"
)
PATH_JSON_RESPONSE_TOKEN_EXPIRED = "/test_files/json/response/token_expired.json"
PATH_JSON_INVALID_FORMAT = "/test_files/json/response/invalid_format.json"
PATH_JSON_RESPONSE_TOKEN_FORMAT_UNRECOGNIZED = (
    "/test_files/json/response/token_format_unrecognized.json"
)
PATH_JSON_NOT_AUTHENTICATE = "/test_files/json/response/not_authenticated.json"
PATH_JSON_RESPONSE_SIP_IDENTITY_NOT_MATCH_CONFUSERID = (
    "/test_files/json/response/error_sip_identity_not_match_confUserID.json"
)


# ----------------------
# -------- CCMP --------
# ----------------------


def test_CCMP_missing_token():
    """Check that an 401 error is returned when no token is given - CCMP authentification verification"""

    with TestClient(app) as client:
        requestBody = get_file_content_as_string(path + PATH_XML_REQUEST_OPTION)
        expectedResponseBody = get_file_content_as_string(
            path + PATH_XML_RESPONSE_AUTHENTICATE_FAILED
        )

        headers = {
            "Content-type": "application/ccmp+xml",
        }

        response = client.post("/xml", headers=headers, content=requestBody)

        assert response.status_code == 401
        assert response.headers.get(
            "WWW-Authenticate"
        ) == EXPECTED_WWW_AUTHENTICATE_HEADER_TO_FORMAT.format(
            description=AUTHENTICATE_FAILED_MESSAGE
        )
        assert compare_two_xml_str(response.text, expectedResponseBody)


def test_CCMP_missing_token_type():
    """Check that an 401 error is returned when a token is used whithout precising its type - CCMP authentification verification"""
    with TestClient(app) as client:
        requestBody = get_file_content_as_string(path + PATH_XML_REQUEST_OPTION)
        expectedResponseBody = get_file_content_as_string(
            path + PATH_XML_RESPONSE_AUTHENTICATE_FAILED
        )

        headers = {
            "Authorization": f"{VALID_TOKEN}",
            "Content-type": "application/ccmp+xml",
        }

        response = client.post("/xml", headers=headers, content=requestBody)

        assert response.status_code == 401
        assert response.headers.get(
            "WWW-Authenticate"
        ) == EXPECTED_WWW_AUTHENTICATE_HEADER_TO_FORMAT.format(
            description=AUTHENTICATE_FAILED_MESSAGE
        )
        assert compare_two_xml_str(response.text, expectedResponseBody)


def test_CCMP_expired_token():
    """Check that an 401 error is returned when an expired token is used - CCMP authentification verification"""
    with TestClient(app) as client:
        requestBody = get_file_content_as_string(path + PATH_XML_REQUEST_OPTION)
        expectedResponseBody = get_file_content_as_string(
            path + PATH_XML_RESPONSE_TOKEN_EXPIRED
        )

        headers = {
            "Authorization": f"Bearer {EXPIRED_TOKEN}",
            "Content-type": "application/ccmp+xml",
        }

        response = client.post("/xml", headers=headers, content=requestBody)

        assert response.status_code == 401
        assert response.headers.get(
            "WWW-Authenticate"
        ) == EXPECTED_WWW_AUTHENTICATE_HEADER_TO_FORMAT.format(
            description="Token is expired"
        )
        assert compare_two_xml_str(response.text, expectedResponseBody)


def test_CCMP_unvalid_token():
    """Check that an 401 error is returned when an unvalidate token is used - CCMP authentification verification"""
    with TestClient(app) as client:
        requestBody = get_file_content_as_string(path + PATH_XML_REQUEST_OPTION)
        expectedResponseBody = get_file_content_as_string(
            path + PATH_XML_INVALID_FORMAT
        )

        headers = {
            "Authorization": f"Bearer {UNVALID_TOKEN}",
            "Content-type": "application/ccmp+xml",
        }

        response = client.post("/xml", headers=headers, content=requestBody)

        assert response.status_code == 401
        assert response.headers.get(
            "WWW-Authenticate"
        ) == EXPECTED_WWW_AUTHENTICATE_HEADER_TO_FORMAT.format(
            description="Invalid header string: 'utf-8' codec can't decode byte 0x88 in position 6: invalid start byte"
        )
        assert compare_two_xml_str(response.text, expectedResponseBody)


def test_CCMP_sip_identity_does_not_match_confUserID():
    """CCMP : sip identity of the token does not match with with the confUserID"""
    with TestClient(app) as client:
        requestBody = get_file_content_as_string(
            path + PATH_CCMP_REQUEST_SIP_IDENTITY_NOT_MATCH_CONFUSERID
        )
        expectedResponseBody = get_file_content_as_string(
            path + PATH_CCMP_RESPONSE_SIP_IDENTITY_NOT_MATCH_CONFUSERID
        )

        headers = {
            "Authorization": f"Bearer {VALID_TOKEN}",
            "Content-type": "application/ccmp+xml",
        }

        response = client.post("/xml", headers=headers, content=requestBody)
        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_valid_token():
    """Check that with a valid token, there is no authentification error - CCMP authentification verification"""
    with TestClient(app) as client:
        requestBody = get_file_content_as_string(path + PATH_XML_REQUEST_OPTION)
        expectedResponseBody = get_file_content_as_string(
            path + PATH_XML_RESPONSE_OPTION
        )

        headers = {
            "Authorization": f"Bearer {VALID_TOKEN}",
            "Content-type": "application/ccmp+xml",
        }

        response = client.post("/xml/", headers=headers, content=requestBody)

        assert compare_two_xml_str(response.text, expectedResponseBody)
        assert response.status_code == 200


# ----------------------
# -------- JSON --------
# ----------------------


def test_JSON_missing_token():
    """Check that an 401 error is returned when no token is given - JSON authentification verification"""
    with TestClient(app) as client:
        confID = "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
        expectedResponseBody = get_file_content_as_json_dict(
            path + PATH_JSON_RESPONSE_AUTHENTICATE_FAILED
        )

        headers = {
            "Content-type": "application/json",
            "confUserID": "xcon-userid:ajorgensen_test_01@sip.linphone.org",
        }
        response = client.get(f"/json/conf/{confID}", headers=headers)

        assert response.status_code == 401
        assert response.headers.get(
            "WWW-Authenticate"
        ) == EXPECTED_WWW_AUTHENTICATE_HEADER_TO_FORMAT.format(
            description=AUTHENTICATE_FAILED_MESSAGE
        )
        assert response.json() == expectedResponseBody


def test_JSON_missing_token_type():
    """Check that an 401 error is returned when a token is used whithout precising its type - JSON authentification verification"""
    with TestClient(app) as client:
        confID = "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
        expectedResponseBody = get_file_content_as_json_dict(
            path + PATH_JSON_RESPONSE_AUTHENTICATE_FAILED
        )
        headers = {
            "Authorization": f"{VALID_TOKEN}",
            "Content-type": "application/json",
            "confUserID": "xcon-userid:ajorgensen_test_01@sip.linphone.org",
        }

        response = client.get(f"/json/conf/{confID}", headers=headers)

        assert response.status_code == 401
        assert response.headers.get(
            "WWW-Authenticate"
        ) == EXPECTED_WWW_AUTHENTICATE_HEADER_TO_FORMAT.format(
            description=AUTHENTICATE_FAILED_MESSAGE
        )
        assert response.json() == expectedResponseBody


def test_JSON_expired_token():
    """Check that an 401 error is returned when an expired token is used - JSON authentification verification"""
    with TestClient(app) as client:
        confID = "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
        expectedResponseBody = get_file_content_as_json_dict(
            path + PATH_JSON_RESPONSE_TOKEN_EXPIRED
        )
        headers = {
            "Authorization": f"Bearer {EXPIRED_TOKEN}",
            "Content-type": "application/json",
            "confUserID": "xcon-userid:ajorgensen_test_01@sip.linphone.org",
        }

        response = client.get(f"/json/conf/{confID}", headers=headers)

        assert response.status_code == 401
        assert response.headers.get(
            "WWW-Authenticate"
        ) == EXPECTED_WWW_AUTHENTICATE_HEADER_TO_FORMAT.format(
            description="Token is expired"
        )
        assert response.json() == expectedResponseBody


def test_JSON_unvalid_token():
    """Check that an 401 error is returned when an unvalidate token is used - JSON authentification verification"""
    with TestClient(app) as client:
        confID = "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
        expectedResponseBody = get_file_content_as_json_dict(
            path + PATH_JSON_INVALID_FORMAT
        )
        headers = {
            "Authorization": f"Bearer {UNVALID_TOKEN}",
            "Content-type": "application/json",
            "confUserID": "xcon-userid:ajorgensen_test_01@sip.linphone.org",
        }

        response = client.get(f"/json/conf/{confID}", headers=headers)

        assert response.status_code == 401
        assert response.headers.get(
            "WWW-Authenticate"
        ) == EXPECTED_WWW_AUTHENTICATE_HEADER_TO_FORMAT.format(
            description="Invalid header string: 'utf-8' codec can't decode byte 0x88 in position 6: invalid start byte"
        )
        assert response.json() == expectedResponseBody


def test_JSON_sip_identity_does_not_match_confUserID():
    """JSON : sip identity of the token does not match with with the confUserID"""
    with TestClient(app) as client:
        confID = "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
        expectedResponseBody = get_file_content_as_json_dict(
            path + PATH_JSON_RESPONSE_SIP_IDENTITY_NOT_MATCH_CONFUSERID
        )
        headers = {
            "Authorization": f"Bearer {VALID_TOKEN}",
            "Content-type": "application/json",
            "confUserID": "xcon-userid:not_match@sip.linphone.org",
        }

        response = client.get(f"/json/conf/{confID}", headers=headers)

        assert response.json() == expectedResponseBody
        assert response.status_code == 400


def test_JSON_valid_token():
    """Check that with a valid token, there is no authentification error - JSON authentification verification"""
    with TestClient(app) as client:
        confID = "xcon:QblPX2X-vx5eTKBULcCfZgpnKv1mQIk33vcvoJ-xmGzC_73bFB2Aun1UvRhFW4as@sip.linphone.org"
        expectedResponseBody = get_file_content_as_json_dict(
            path + PATH_JSON_RESPONSE_RETRIEVE_CONF
        )
        headers = {
            "Authorization": f"Bearer {VALID_TOKEN}",
            "Content-type": "application/json",
            "confUserID": "xcon-userid:ajorgensen_test_01@sip.linphone.org",
        }
        response = client.get(f"/json/conf/{confID}", headers=headers)

        assert response.status_code == 200
        assert response.json() == expectedResponseBody
