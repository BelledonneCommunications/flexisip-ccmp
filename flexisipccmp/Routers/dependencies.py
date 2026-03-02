# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import logging
import re
from typing import Annotated
from urllib.parse import unquote
from lxml import etree as LET
from fastapi import Depends, HTTPException, Header, Request
from flexisipccmp.Utils.FieldsUtils import fieldsUtils
from flexisipccmp.Utils.XML_Convertor import get_ccmp_request_from_request, getCCMPRequestFromXML

logger = logging.getLogger(__name__)

# --- CCMP REQUEST ---


def check_ccmp_post_header(content_type: Annotated[str, Header()]):
    """
    Check if a request is implementing the following ccmp rules :

    Parameters:
    - Header 'Content-type' is 'application/ccmp+xml'

    Raise: HTTPException if header is invalid
    """
    if content_type != "application/ccmp+xml":
        logger.warning(
            "Request does not have the content-type header to 'application/ccmp+xml'; received: '%s'",
            content_type,
        )
        raise HTTPException(
            400, "Invalid header : 'Content-type' must be 'application/ccmp+xml'"
        )

async def get_request_url(request: Request) -> str:
    """Get the request URL

    Args:
        request (Request): The request

    Returns:
        _type_: The url
    """
    return request.url


async def get_request_method(request: Request) -> str:
    """Get the request method

    Args:
        request (Request): The request

    Returns:
        str: The method
    """
    return request.method

async def get_request_xcon_userid(
    request: Request, content_type: Annotated[str, Header()]
) -> str:
    """Get the xcon user id from a request.
    Find it in header if content-type is application/json
    Find it in body iff content-type is application/ccmp+xml

    Args:
        request (Request): The request
        content_type (Annotated[str, Header): The content-type header

    Raises:
        HTTPException: If could not find information

    Returns:
        str: The xcon user id 
    """
    try:
        xcon_user_id = None
        if content_type == "application/ccmp+xml":
            ccmp_request = await get_ccmp_request_from_request(request)
            xcon_user_id = ccmp_request.confUserId
        elif content_type == "application/json":
            xcon_user_id = request.headers.get("ConfUserID")

        if xcon_user_id is None or not fieldsUtils.checkXCONUserID(xcon_user_id):
            raise HTTPException(400)

        return xcon_user_id
    except HTTPException as exc:
        raise exc
    except Exception as exc:
        raise HTTPException(
            detail="confUserID could not be None or invalid", status_code=400
        ) from exc

async def get_request_username(xcon_userid: str = Depends(get_request_xcon_userid)) -> str:
    """Get the username of the user id from a request.
    Find it in header if content-type is application/json
    Find it in body iff content-type is application/ccmp+xml

    Args:
        xcon_userid (str): The xcon user id

    Raises:
        HTTPException: Could not find username

    Returns:
        str: The username
    """
    try:
        return unquote(fieldsUtils.getUsernameFromXCONUserID(xcon_userid))
    except Exception as exc:
        raise HTTPException(
            detail="Could not retrieve username of this request from userid", status_code=400
        ) from exc

async def get_request_domain(xcon_userid: str = Depends(get_request_xcon_userid)) -> str:
    """Get the domain of the user id from a request.
    Find it in header if content-type is application/json
    Find it in body iff content-type is application/ccmp+xml
    Args:
        xcon_userid (str): The xcon user id

    Raises:
        HTTPException: Could not find domain

    Returns:
        str: The domain
    """
    try:
        return fieldsUtils.getDomainFromXCONUserID(xcon_userid)
    except Exception as exc:
        raise HTTPException(
            detail="Could not retrieve domain of this request from userid", status_code=400
        ) from exc

    