# Copyright (C) 2010-2024 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import os
from fastapi.testclient import TestClient
from flexisipccmp.main import app
from test.utils import compareTwoXMLStr, getFileContentAsJSONDict, getFileContentAsString, getValidToken

path = os.path.dirname(os.path.abspath(__file__))

VALID_TOKEN = getValidToken()

VALID_HEADER = {
    "Authorization": f"Bearer {VALID_TOKEN}",
    "Content-type": "application/ccmp+xml",
}

# --- File Path
# XML Request
PATH_CCMP_REQUEST_RETRIEVE_CONF = "/../common/request/retrieve_conf.xml"
PATH_CCMP_REQUEST_MISSING_NAMESPACE = "/test_files/ccmp/request/missing_namespace.xml"
PATH_CCMP_REQUEST_MISSING_TYPE = "/test_files/ccmp/request/missing_type.xml"
PATH_CCMP_REQUEST_TYPE_DIFFERENT = "/test_files/ccmp/request/type_different.xml"
PATH_CCMP_REQUEST_MULTIPLE_TYPE = "/test_files/ccmp/request/multiple_type.xml"
PATH_CCMP_REQUEST_OPERATION_DOES_NOT_EXISTS = "/test_files/ccmp/request/operation_does_not_exist.xml"
PATH_CCMP_REQUEST_OPERATION_MISSING = "/test_files/ccmp/request/operation_missing.xml"
PATH_CCMP_REQUEST_OPERATION_NOT_EXPECTED = "/test_files/ccmp/request/operation_not_expected.xml"
PATH_CCMP_REQUEST_OPERATION_TOO_MUCH = "/test_files/ccmp/request/operation_too_much.xml"
PATH_CCMP_REQUEST_REQUEST_NOT_EXIST = "/test_files/ccmp/request/request_not_exist.xml"
PATH_CCMP_REQUEST_REQUEST_NOT_IMPLEMENTED = "/test_files/ccmp/request/request_not_implemented.xml"
PATH_CCMP_REQUEST_INCORRECT_ELEMENT = "/test_files/ccmp/request/incorrect_element.xml"
PATH_CCMP_REQUEST_MISSING_ELEMENT = "/test_files/ccmp/request/missing_element.xml"
PATH_CCMP_REQUEST_SIP_IDENTITY_NOT_MATCH_CONFUSERID = "/test_files/ccmp/request/sip_identity_not_match_confUserID.xml"
# XML Response
PATH_CCMP_RESPONSE_COULD_NOT_CONVERT_BODY_TO_XML = "/test_files/ccmp/response/error_could_not_convert_body_to_xml.xml"
PATH_CCMP_RESPONSE_MISSING_TYPE = "/test_files/ccmp/response/error_missing_type.xml"
PATH_CCMP_RESPONSE_TYPE_DIFFERENT = "/test_files/ccmp/response/error_type_different.xml"
PATH_CCMP_RESPONSE_MULTIPLE_TYPE = "/test_files/ccmp/response/error_multiple_type.xml"
PATH_CCMP_RESPONSE_OPERATION_DOES_NOT_EXISTS = "/test_files/ccmp/response/error_operation_does_not_exist.xml"
PATH_CCMP_RESPONSE_OPERATION_MISSING = "/test_files/ccmp/response/error_operation_missing.xml"
PATH_CCMP_RESPONSE_OPERATION_NOT_EXPECTED = "/test_files/ccmp/response/error_operation_not_expected.xml"
PATH_CCMP_RESPONSE_OPERATION_TOO_MUCH = "/test_files/ccmp/response/error_operation_too_much.xml"
PATH_CCMP_RESPONSE_REQUEST_NOT_EXIST = "/test_files/ccmp/response/error_request_not_exist.xml"
PATH_CCMP_RESPONSE_REQUEST_NOT_IMPLEMENTED = "/test_files/ccmp/response/error_request_not_implemented.xml"
PATH_CCMP_RESPONSE_INCORRECT_ELEMENT = "/test_files/ccmp/response/error_incorrect_element.xml"
PATH_CCMP_RESPONSE_MISSING_ELEMENT = "/test_files/ccmp/response/error_missing_element.xml"
PATH_CCMP_RESPONSE_SIP_IDENTITY_NOT_MATCH_CONFUSERID = (
    "/test_files/ccmp/response/error_sip_identity_not_match_confUserID.xml"
)
# JSON Response
PATH_CCMP_RESPONSE_NO_CONTENT = "/test_files/ccmp/response/error_no_content.xml"
PATH_CCMP_RESPONSE_NO_CONTENT_TYPE = "/test_files/ccmp/response/error_content_type_missing.json"
PATH_CCMP_RESPONSE_BAD_CONTENT_TYPE = "/test_files/ccmp/response/error_content_type_ccmp.json"


def test_CCMP_no_content_type():
    """Check CCMP request when content-type header is missing"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_RETRIEVE_CONF)
        expectedResponseBody = getFileContentAsJSONDict(path + PATH_CCMP_RESPONSE_NO_CONTENT_TYPE)

        headers = {
            **VALID_HEADER,
            "Content-type": "",
        }

        response = client.post("/xml", headers=headers, content=requestBody)

        assert response.json() == expectedResponseBody
        assert response.status_code == 400


def test_CCMP_bad_content_type():
    """Check CCMP request when content-type header is incorrect"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_RETRIEVE_CONF)
        expectedResponseBody = getFileContentAsJSONDict(path + PATH_CCMP_RESPONSE_BAD_CONTENT_TYPE)

        headers = {
            **VALID_HEADER,
            "Content-type": "application/xml",
        }

        response = client.post("/xml", headers=headers, content=requestBody)

        assert response.json() == expectedResponseBody
        assert response.status_code == 400


def test_CCMP_no_content():
    """Check CCMP request when the body does not contain content"""
    with TestClient(app) as client:
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_NO_CONTENT)
        response = client.post("/xml", headers=VALID_HEADER)

        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 422


def test_CCMP_content_not_xml():
    """Check CCMP request when the body does content is not an xml element"""
    with TestClient(app) as client:
        requestBody = '{"toto": "hello"}'
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_COULD_NOT_CONVERT_BODY_TO_XML)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)

        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 422


def test_CCMP_namespace_missing():
    """Check CCMP request when the xml body is missing a namespace"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_MISSING_NAMESPACE)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_COULD_NOT_CONVERT_BODY_TO_XML)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 422


def test_CCMP_missing_request_type():
    """Check CCMP request when the request type is incorrect"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_MISSING_TYPE)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_MISSING_TYPE)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_request_type_different_from_request():
    """CCMP : body request type attribute in ccmpResponse element does not correspond to ccmpResponse element content"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_TYPE_DIFFERENT)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_TYPE_DIFFERENT)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_request_multiple_type():
    """CCMP : Body contain multiple request"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_MULTIPLE_TYPE)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_MULTIPLE_TYPE)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_missing_operation():
    """CCMP : Operation is missing in body"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_OPERATION_MISSING)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_OPERATION_MISSING)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)

        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_not_expected_operation():
    """CCMP : Operation not expected in body"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_OPERATION_NOT_EXPECTED)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_OPERATION_NOT_EXPECTED)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)

        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_unexisting_operation():
    """CCMP : Operation in body does not exist"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_OPERATION_DOES_NOT_EXISTS)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_OPERATION_DOES_NOT_EXISTS)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)

        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_too_much_operation():
    """CCMP : Multiple operation are in the body"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_OPERATION_TOO_MUCH)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_OPERATION_TOO_MUCH)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)

        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_request_does_not_exist():
    """CCMP : Request does not exist"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_REQUEST_NOT_EXIST)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_REQUEST_NOT_EXIST)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_request_not_implemented():
    """CCMP : Request is not implemented"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_REQUEST_NOT_IMPLEMENTED)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_REQUEST_NOT_IMPLEMENTED)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert response.status_code == 501
        assert compareTwoXMLStr(response.text, expectedResponseBody)


def test_CCMP_incorrect_element():
    """CCMP : Incorrect element in the body"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_INCORRECT_ELEMENT)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_INCORRECT_ELEMENT)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_missing_element():
    """CCMP : Element is missing in the body"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_MISSING_ELEMENT)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_MISSING_ELEMENT)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400


def test_CCMP_sip_identity_does_not_match_confUserID():
    """CCMP : sip identity of the token does not match with with the confUserID"""
    with TestClient(app) as client:
        requestBody = getFileContentAsString(path + PATH_CCMP_REQUEST_SIP_IDENTITY_NOT_MATCH_CONFUSERID)
        expectedResponseBody = getFileContentAsString(path + PATH_CCMP_RESPONSE_SIP_IDENTITY_NOT_MATCH_CONFUSERID)
        response = client.post("/xml", headers=VALID_HEADER, content=requestBody)
        assert compareTwoXMLStr(response.text, expectedResponseBody)
        assert response.status_code == 400
