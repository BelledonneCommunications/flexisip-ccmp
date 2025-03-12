# Copyright (C) 2010-2024 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import os
import logging
from typing import Union
from fastapi.concurrency import asynccontextmanager
from lxml import etree as LET
from fastapi import FastAPI, Request, Response
from io import BytesIO
from flexisipccmp.CCMPRequestManager.ccmpRequest import CCMPResponse
from flexisipccmp.Routers.dependencies import AuthenticatePayloadChecker
from flexisipccmp.Utils.ConfigUtils import AppConfig, readConfig
from flexisipccmp.LinphoneSDKManager.LinphoneSDKManager import SDKManager
from flexisipccmp.Utils.XML_Convertor import getXMLFromCCMPResponse
from flexisipccmp.customExceptions import HTTPCCMPException
from flexisipccmp.Routers import jsonRouter, xmlRouter
from fastapi.middleware.cors import CORSMiddleware

logger = logging.getLogger(__name__)

path = os.path.dirname(os.path.abspath(__file__))

configPath = path


class CCMPException(Exception):
    """
    The exception for CCMP Request
    - description : description of the exception
    - httpErrorCode : (optional) http error to return
    """

    def __init__(self, description: str, httpErrorCode: Union[int, None] = None):
        self.description = description
        self.httpErrorCode = httpErrorCode


# --- Get the config
config: AppConfig = readConfig(configPath)

# --- Set the logging
logging.basicConfig(
    filename=config.flexisipCCMP.log_path + "/ccmp.log",
    level=logging.DEBUG,
    format="[%(asctime)s]\t%(levelname)s:\t%(filename)s/%(processName)s/%(threadName)s\t%(message)s",
)


# Create the sdk Manager that contain the factory and the core
linphoneSDKManager = SDKManager(config)

# Create the authentication checker
authenticatePayloadChecker = AuthenticatePayloadChecker(config) if config.flexisipCCMP.enable_authentication else None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Function call before and after start of FastAPI

    Parameters:
    - app : The FastAPI app
    """

    # --- Run at startup ---
    # Start the core manager
    linphoneSDKManager.getCoreManager("coreManager").start()
    # Start authenticate certs update
    if authenticatePayloadChecker:
        authenticatePayloadChecker.start()
    # --- End run at startup
    logger.info("Start FastAPI")

    yield

    logger.info("Shutting Down FastAPI")
    # --- Run on shutdown ---
    # Stop the core manager
    linphoneSDKManager.stopCoreManagers()
    # --- End run on shutdown


# --- Create and initialize the FastAPI app ---
description = """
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
    description=description,
    version="0.1.0",
    terms_of_service="https://www.linphone.org/general-terms",
)

# Create and links routers to the main app
xmlRouter.XMLRouter(linphoneSDKManager, config, authenticatePayloadChecker)
jsonRouter.JSONRouter(linphoneSDKManager, config, authenticatePayloadChecker)

origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Add an exception handler for ccmp request to return ccmp response when request are XML
@app.exception_handler(HTTPCCMPException)
async def http_ccmp_exception_handler(request: Request, exc: HTTPCCMPException):
    ccmpResponse = (
        exc.ccmpResponse
        if exc.ccmpResponse is not None
        else CCMPResponse(
            confUserID="",
            responseCode=exc.status_code,
            typeOfRequest=None,
            responseString=str(exc.detail),
        )
    )

    ccmpResponseXML: LET._Element = getXMLFromCCMPResponse(ccmpResponse, config)
    f = BytesIO()
    et = LET.ElementTree(ccmpResponseXML)
    et.write(f, encoding="utf-8", xml_declaration=True)
    responseContent = f.getvalue().decode()
    logger.warning(f"Return an error with status {exc.status_code}: {responseContent}")
    return Response(content=responseContent, status_code=exc.status_code, headers=exc.headers)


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
