# Copyright (C) 2010-2024 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

from typing import Dict
from fastapi import HTTPException
from flexisipccmp.CCMPRequestManager.ccmpRequest import CCMPResponse


class HTTPCCMPException(HTTPException):
    """
    Define an HTTP CCMP Exception. It is the same object as an HTTPException, except detail that need to be a CCMPResponse
    """

    ccmpResponse: CCMPResponse | None = None

    def __init__(
        self,
        status_code: int,
        detail: CCMPResponse | str,
        headers: Dict[str, str] | None = None,
    ) -> None:
        super().__init__(status_code, detail, headers)
        if isinstance(detail, CCMPResponse):
            self.ccmpResponse = detail


class UpdateCertsException(Exception):
    pass
