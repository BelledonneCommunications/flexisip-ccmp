# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import logging
from pathlib import Path
import re
from typing import Union
from io import BytesIO
from lxml import etree as LET
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.concurrency import asynccontextmanager
from fastapi.exception_handlers import http_exception_handler
from fastapi.middleware.cors import CORSMiddleware
from flexisipccmp.CCMPRequestManager.ccmpRequest import CCMPRequest, CCMPResponse
from flexisipccmp.Routers.Authentication.AuthManager import AuthManager
from flexisipccmp.Utils.ConfigUtils import config
from flexisipccmp.LinphoneSDKManager.LinphoneSDKManager import SDKManager
from flexisipccmp.Utils.XML_Convertor import (
    getCCMPRequestFromXML,
    getXMLFromCCMPResponse,
)
from flexisipccmp.customExceptions import HTTPCCMPException
from flexisipccmp.Routers import jsonRouter, xmlRouter

logger = logging.getLogger(__name__)


class CCMPException(Exception):
    """
    The exception for CCMP Request
    - description : description of the exception
    - httpErrorCode : (optional) http error to return
    """

    def __init__(self, desc: str, httpErrorCode: Union[int, None] = None):
        self.description = desc
        self.httpErrorCode = httpErrorCode


# --- Set the logging
Path(config.flexisipCCMP.log_path).mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    filename=config.flexisipCCMP.log_path + "/ccmp.log",
    level=logging.DEBUG,
    format="[%(asctime)s]\t%(levelname)s:\t%(filename)s/%(processName)s/%(threadName)s\t%(message)s",
)


# Create the sdk Manager that contain the factory and the core
linphoneSDKManager = SDKManager()

# Create the authentication checker
authManager = AuthManager()


@asynccontextmanager
async def lifespan(fast_api_app: FastAPI):
    """
    Function call before and after start of FastAPI

    Parameters:
    - app : The FastAPI app
    """

    # --- Run at startup ---
    # Start the core manager
    linphoneSDKManager.getCoreManager("coreManager").start()
    # Start authenticate certs update
    if authManager and hasattr(authManager, "start"):
        authManager.start()
    # --- End run at startup
    logger.info("Start FastAPI")

    yield

    logger.info("Shutting Down FastAPI")
    # --- Run on shutdown ---
    # Stop the core manager
    linphoneSDKManager.stopCoreManagers()
    # --- End run on shutdown


# --- Create and initialize the FastAPI app ---
DESCRIPTION = """
Flexisip CCMP is an API to manage Linphone conferences.

## Usage

You could use two types of request:

* XML requests implementing the CCMP (one endpoint : /xml/)
* JSON requests (the other endpoints)

### Recommendation

We recommend using the POST request to /xml/ for several reasons:

* This endpoint is notably more tested than the other ones
* It implements the CCMP defined in [RFC6503](https://www.rfc-editor.org/rfc/rfc6503.html)
"""

app = FastAPI(
    lifespan=lifespan,
    title="flexisip-ccmp",
    description=DESCRIPTION,
    version="0.1.0",
    terms_of_service="https://www.linphone.org/general-terms",
)

auth_dependency = authManager.get_auth_dependency()


# Create and links routers to the main app
xmlRouter.XMLRouter(linphoneSDKManager, auth_dependency)
jsonRouter.JSONRouter(linphoneSDKManager, auth_dependency)

origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(HTTPException)
async def ccmp_exception_handler(request: Request, exc: HTTPException) -> Response:
    """Create the response to send to the user from an HTTPException

    Args:
        request (Request): The original request
        exc (HTTPException): The HTTPException raised

    Returns:
        Response: The response to send
    """

    contentType = request.headers.get("Content-Type")
    if contentType == "application/ccmp+xml":
        ccmp_request: Union[CCMPRequest, None] = None
        try:
            body = await request.body()
            body = re.sub(r"<\?xml.*\?>", "", body.decode("utf-8"))
            ccmp_request_xml = LET.fromstring(body)
            ccmp_request = getCCMPRequestFromXML(ccmp_request_xml)
        except Exception:
            logger.warning("Could not extract ccmpRequest for better error response")
        ccmp_response = CCMPResponse(
            confUserID=ccmp_request.confUserId if ccmp_request else None,
            responseCode=exc.status_code,
            typeOfRequest=None,
            responseString=exc.detail,
            operation=None,
            confObjID=ccmp_request.confObjId if ccmp_request else None,
        )
        ccmp_response_xml: LET._Element = getXMLFromCCMPResponse(ccmp_response)
        f = BytesIO()
        et = LET.ElementTree(ccmp_response_xml)
        et.write(f, encoding="utf-8", xml_declaration=True)
        response_content = f.getvalue().decode()
        if exc.headers is None:
            exc.headers = dict()
        exc.headers.update({"Content-Type": "application/ccmp+xml"})
        logger.warning(
            "Return an error with status %s:\n%s\n%s",
            exc.status_code,
            exc.headers,
            response_content,
        )
        return Response(
            content=response_content, status_code=exc.status_code, headers=exc.headers
        )
    else:
        return await http_exception_handler(request, exc)


# Add an exception handler for ccmp request to return ccmp response when request are XML
@app.exception_handler(HTTPCCMPException)
async def http_ccmp_exception_handler(
    request: Request, exc: HTTPCCMPException
) -> Response:
    """Create the response to send to the user from an HTTPCCMPException

    Args:
        request (Request): The original request
        exc (HTTPCCMPException): The HTTPCCMPException raised

    Returns:
        Response: The response to send
    """

    ccmp_response = (
        exc.ccmpResponse
        if exc.ccmpResponse is not None
        else CCMPResponse(
            confUserID="",
            responseCode=exc.status_code,
            typeOfRequest=None,
            responseString=str(exc.detail),
        )
    )

    ccmp_response_xml: LET._Element = getXMLFromCCMPResponse(ccmp_response)
    f = BytesIO()
    et = LET.ElementTree(ccmp_response_xml)
    et.write(f, encoding="utf-8", xml_declaration=True)
    response_content = f.getvalue().decode()
    logger.warning(
        "Return an error with status %s: %s", exc.status_code, response_content
    )
    return Response(
        content=response_content, status_code=exc.status_code, headers=exc.headers
    )


if config.flexisipCCMP.use_xml_endpoints:
    app.include_router(
        xmlRouter.router,
        prefix="/xml",
    )

if config.flexisipCCMP.use_json_endpoints:
    app.include_router(
        jsonRouter.router,
        prefix="/json",
    )
