# Copyright (C) 2010-2024 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import asyncio
import re
from threading import Lock
import datetime
from typing import Any, Annotated, Union
from fastapi import HTTPException, Request, status, Header
from keycloak import KeycloakGetError, KeycloakOpenID
import pytz
from flexisipccmp.Utils.ConfigUtils import AppConfig
from flexisipccmp.Utils.FieldsUtils import FieldsUtils
from flexisipccmp.customExceptions import HTTPCCMPException, UpdateCertsException
import jwt
import logging
import cryptography.x509

logger = logging.getLogger(__name__)

AUTHORIZATION_BEARER_HEADER_REGEXP = r"Bearer\s([\w-]*\.[\w-]*\.[\w-]*)"

# --- AUTHENTICATE ---

AUTHENTICATE_FAILED_MESSAGE = "Authenticate failed"
INVALID_TOKEN_ERROR = 'error="invalid_token"'
ERROR_DESCRIPTION_TO_FORMAT = 'error_description="{description}"'
WWW_AUTHENTICATE = "WWW-Authenticate"


class AuthenticatePayloadChecker:
    """
    Singleton class to check the authenticate payload
    """

    # Static variable
    _instance = None
    _config: AppConfig
    _lock: Lock = Lock()
    _tokenURL: str
    _issuerURL: str
    _certs: dict[str, str] = {}
    _keycloak_openid: KeycloakOpenID
    _started: bool = False
    _forceUpdateCertsEvent: asyncio.Event = asyncio.Event()
    _certsUpdatedEvent: asyncio.Event = asyncio.Event()
    _authenticate_failed_minimal_header: str

    def __new__(cls, config: AppConfig):
        logger.debug("Create a new AuthenticatePayloadChecker")
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(AuthenticatePayloadChecker, cls).__new__(cls)
                # Initialization
                cls._config = config
                if cls._config.keycloak is None:
                    logger.error(
                        "Try to create authenticate dependency but config is none"
                    )
                    cls._instance = None
                    raise Exception(
                        "Try to create authenticate dependency but config is none"
                    )
                cls._keycloak_openid = KeycloakOpenID(
                    server_url=cls._config.keycloak.server_url,
                    client_id=cls._config.keycloak.client_id,
                    realm_name=cls._config.keycloak.realm_name,
                    verify=True,
                )
                well_know = cls._keycloak_openid.well_known()
                if (
                    not well_know
                    or not isinstance(well_know, dict)
                    or not well_know.get("token_endpoint")
                    or not isinstance(well_know.get("token_endpoint"), str)
                    or not well_know.get("issuer")
                    or not isinstance(well_know.get("issuer"), str)
                ):
                    logger.error(
                        f"Well_know of keycloak {well_know} is not a validate instance"
                    )
                    cls._instance = None
                    raise Exception(
                        f"Well_know of keycloak {well_know} is not a validate instance"
                    )
                cls._tokenURL = well_know["token_endpoint"]
                cls._issuerURL = well_know["issuer"]
                cls._authenticate_failed_minimal_header = (
                    f'Bearer realm="{cls._config.keycloak.realm_name}"'
                )
        return cls._instance

    def start(self):
        """
        Start the task to update the certs
        """
        logger.debug("Start AuthenticatePayloadChecker")
        if not self._started:
            self._started = True
            asyncio.create_task(self.updateCertsTask())

    def updateCerts(self) -> None:
        """
        Update the certs from the keycloak.
        If a certificate is invalid, ignore it.

        Raise:
        - UpdateCertsException if response from keycloak server is not OK or if content does not match {"keys": [...]}
        - Exception if an exception occurred in treatment
        """
        logger.info("Update keycloak certs")
        try:
            # Check the certs object
            newCerts = self._keycloak_openid.certs()
            if not isinstance(newCerts, dict):
                logger.error("Certs obtained from keycloak are not a dictionary")
                raise UpdateCertsException()
            keys = newCerts.get("keys")
            if not isinstance(keys, list):
                logger.error("Certs['keys'] obtained from keycloak is not a list")
                raise UpdateCertsException()
            self._certs.clear()
            for key in keys:
                # Read all certs, ignore them if they have an error
                if not isinstance(key, dict):
                    logger.warning(f"Certs['keys'] key {key} is not a dict")
                    continue
                kid = key.get("kid")
                if not kid or not isinstance(kid, str):
                    logger.warning(
                        f"Certs['keys'] key 'kid' attribute is not a str: {key}"
                    )
                    continue
                x5c = key.get("x5c")
                if (
                    not x5c
                    or not isinstance(x5c, list)
                    or not len(x5c) > 0
                    or not isinstance(x5c[0], str)
                ):
                    logger.warning(
                        f"Certs['keys'] key 'x5c' attribute is not a non-empty list of str : {key}"
                    )
                    continue
                if key.get("use") != "sig":
                    logger.warning(
                        f"Certs['keys'] key 'use' attribute does not have the value 'sig': {key}"
                    )
                    continue
                x5cValue = x5c[0]
                try:
                    decoded_cert = cryptography.x509.load_pem_x509_certificate(
                        f"-----BEGIN CERTIFICATE-----\n{x5cValue}\n-----END CERTIFICATE-----".encode()
                    )
                except ValueError:  # Raise if can not decode certificate
                    logger.warning(
                        f"Certs['keys'] key 'x5c' attribute could not be decoded: '{x5cValue}'"
                    )
                    continue
                except Exception as e:
                    raise e
                utc = pytz.UTC
                # Check validity of certificate
                if decoded_cert.not_valid_after_utc < utc.localize(
                    datetime.datetime.now()
                ):
                    logger.warning(
                        f"Cert ['keys'] key 'x5c' attribute is not valid : '{decoded_cert.not_valid_after_utc}' >= '{utc.localize(datetime.datetime.now())}'"
                    )
                    continue
                self._certs[kid] = x5cValue
            logger.info(f"New certs : {self._certs}")
        except (
            KeycloakGetError
        ):  # Raise when could not get the certificates from the keycloak server
            logger.warning("Could not update certs")
            self._certs = self.getValidCerts(self._certs)
            raise UpdateCertsException()
        except Exception as e:
            raise e

    async def updateCertsTask(self) -> None:
        """
        Task that update the certs following those conditions:
        - _forceUpdateCertsEvent event catch: update immediately
        - Previous update failed: wait config.keycloak.update_certs_error_time minutes before a new update
        - Previous update success: wait config.keycloak.update_certs_time minutes before a new update

        Raise: Exception if a exception, except UpdateCertsException and asyncio.TimeoutError occurred during treatment
        """
        logger.debug("Run update keycloak certs")
        while self._started:
            logger.debug("Try to retrieve certs")
            if self._config.keycloak is None:
                logger.error("Could not get certs if keycloak config is None")
                return
            self._forceUpdateCertsEvent.clear()
            wait_timer = float(self._config.keycloak.update_certs_time) * 60
            try:
                self.updateCerts()
            except UpdateCertsException:
                logger.warning("Certs have not been updated")
                wait_timer = float(self._config.keycloak.update_certs_error_time) * 60
            else:
                logger.info("Certs have been updated")
                wait_timer = float(self._config.keycloak.update_certs_time) * 60
            finally:
                self._certsUpdatedEvent.clear()
                self._certsUpdatedEvent.set()
            try:
                await asyncio.wait_for(self._forceUpdateCertsEvent.wait(), wait_timer)
            except asyncio.TimeoutError:
                logger.debug("Update certs after timeout")
            except Exception as e:
                raise e
            else:
                logger.debug("Update certs after forcing event")

    def getValidCerts(self, certs: dict[str, str]) -> dict[str, str]:
        """
        Check validity for each certificate and return those that are still valid

        Parameters:
        - certs: A dict of the certs to check

        Return: The dict with only tha non-expired certs

        Raise: Exception if an Exception occurred in process
        """
        res: dict[str, str] = {**certs}
        try:
            for key, cert in res.items():
                decoded_cert = cryptography.x509.load_pem_x509_certificate(
                    f"-----BEGIN CERTIFICATE-----\n{cert}\n-----END CERTIFICATE-----".encode()
                )
                utc = pytz.UTC
                if decoded_cert.not_valid_after_utc < utc.localize(
                    datetime.datetime.now()
                ):
                    res.pop(key)
            return res
        except Exception as e:
            raise e

    async def getCertForKID(self, kid: str) -> Union[str, None]:
        """
        Get the certificate for a kid in the cache
        If not found, reload the cache one time

        Parameters:
        - kid: The kid of the certificate

        Return: The certificate if the kid exist, None otherwise
        """
        logger.debug(f"Get cert for kid {kid}")
        entry = self._certs.get(kid)
        if entry is None:
            logger.info(f"Could not find certs for {kid}, reload certs")
            try:
                self._forceUpdateCertsEvent.clear()
                self._forceUpdateCertsEvent.set()
                await asyncio.wait_for(self._certsUpdatedEvent.wait(), 30)
                self._certsUpdatedEvent.clear()
                entry = self._certs.get(kid)
                if entry is None:
                    logger.warning(
                        f"Could not find certs for {kid} even after reloading certs"
                    )
                    return None
            except Exception as e:
                raise e
        cert = "-----BEGIN CERTIFICATE-----\n" f"{entry}" "\n-----END CERTIFICATE-----"
        logger.debug(f"Founded cert : {cert}")
        return cert

    def get_authenticate_payload(self, isCCMPRequest: bool):
        """
        Create an async callback to check the authentication and return the token if correct

        Parameters :
        - isCCMPRequest : Does the request is a ccmp one

        Return : The callback function
        """

        fieldsUtils = FieldsUtils(self._config)

        async def callback(request: Request) -> dict[Any, Any]:
            """
            Check and return the credential of a request.

            Parameters :
            - authorization : Header 'Authorization'

            Return : The dict containing the elements of the token

            Raise: HTTPException or HTTPCCMPException if credential is invalid
            """
            try:
                if self._config.flexisipCCMP.enable_authentication is False:
                    logger.error(
                        "Could not check authentication if config.flexisipCCMP.enable_authentication is false"
                    )
                    raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        detail=AUTHENTICATE_FAILED_MESSAGE,
                    )
                if self._config.keycloak is None:
                    logger.error(
                        "Could not check authentication if config.keycloak is None"
                    )
                    raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                        detail=AUTHENTICATE_FAILED_MESSAGE,
                    )
                authorization = request.headers.get("Authorization")
                if authorization is None:
                    logger.warning("Could not get token from request")
                    raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=AUTHENTICATE_FAILED_MESSAGE,
                        headers={
                            WWW_AUTHENTICATE: f"{self._authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                        },
                    )
                logger.info(f"Check authorization header {authorization}")
                token = re.match(AUTHORIZATION_BEARER_HEADER_REGEXP, authorization)
                if token is None:
                    logger.warning("Could not get token from request")
                    raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=AUTHENTICATE_FAILED_MESSAGE,
                        headers={
                            WWW_AUTHENTICATE: f"{self._authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                        },
                    )
                token = token.group(1)
                try:
                    partial_decoded_token = jwt.api_jwt.decode_complete(
                        token, algorithms=["RS256"], options={"verify_signature": False}
                    )
                except Exception as e:
                    logger.warning(e)
                    raise e
                logger.debug(f"First decode of token : {partial_decoded_token}")
                target_kid = partial_decoded_token["header"]["kid"]
                target_alg = partial_decoded_token["header"]["alg"]

                try:
                    decodedToken = self._keycloak_openid.decode_token(
                        token,
                        key=await self.getCertForKID(target_kid),
                        algorithms=[target_alg],
                        options={
                            "verify_signature": True,
                            "verify_aud": False,
                            "exp": True,
                        },
                    )
                except Exception as e:
                    logger.warning(e)
                    raise e
                logger.debug(f"Token received: {decodedToken}")

                if decodedToken is None:
                    logger.warning("Decoded token is none")
                    raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=AUTHENTICATE_FAILED_MESSAGE,
                        headers={
                            WWW_AUTHENTICATE: f"{self._authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                        },
                    )

                # --- Check token validity - cf https://openid.net/specs/openid-connect-core-1_0.html#TokenEndpoint
                # Issuer Identifier - Check presence, type, value
                iss = decodedToken.get("iss")
                if iss is None:
                    logger.warning("iss is not present in token")
                    raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=AUTHENTICATE_FAILED_MESSAGE,
                        headers={
                            WWW_AUTHENTICATE: f"{self._authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                        },
                    )
                if type(iss) is not str:
                    logger.warning("Token iss is not a string")
                    raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=AUTHENTICATE_FAILED_MESSAGE,
                        headers={
                            WWW_AUTHENTICATE: f"{self._authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                        },
                    )
                if iss != self._issuerURL:
                    logger.warning(
                        f"Token iss does not match with issuer {self._issuerURL}"
                    )
                # Subject Identifier - Check presence, type, ascii char, len
                sub = decodedToken.get("sub")
                if sub is None:
                    logger.warning("sub is not present in token")
                    raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=AUTHENTICATE_FAILED_MESSAGE,
                        headers={
                            WWW_AUTHENTICATE: f"{self._authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                        },
                    )
                if type(sub) is not str:
                    logger.warning("Token sub is not a string")
                    raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=AUTHENTICATE_FAILED_MESSAGE,
                        headers={
                            WWW_AUTHENTICATE: f"{self._authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                        },
                    )
                if not sub.isascii():
                    error_detail = "Token sub is not composed only of ascii characters"
                    logger.warning(error_detail)
                    raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=error_detail,
                        headers={
                            WWW_AUTHENTICATE: f"{self._authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=error_detail)}"
                        },
                    )
                if len(sub) > 255:
                    error_detail = "Token sub is not composed only of ascii characters"
                    logger.warning(error_detail)
                    raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=error_detail,
                        headers={
                            WWW_AUTHENTICATE: f"{self._authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=error_detail)}"
                        },
                    )
                # Audience(s) - Check presence, type
                aud = decodedToken.get("aud")
                if aud is None:
                    logger.warning("aud is not present in token")
                    raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=AUTHENTICATE_FAILED_MESSAGE,
                        headers={
                            WWW_AUTHENTICATE: f"{self._authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=error_detail)}"
                        },
                    )
                if type(aud) is list:
                    if not self._config.keycloak.audience in aud:
                        logger.warning("Token aud does not have the audience awaited")
                        raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                            status_code=status.HTTP_401_UNAUTHORIZED,
                            detail=AUTHENTICATE_FAILED_MESSAGE,
                        headers={
                            WWW_AUTHENTICATE: f"{self._authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                        },
                        )
                elif type(aud) is str:
                    if aud != self._config.keycloak.audience:
                        logger.warning("Token aud does not equal the audience awaited")
                        raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                            status_code=status.HTTP_401_UNAUTHORIZED,
                            detail=AUTHENTICATE_FAILED_MESSAGE,
                        headers={
                            WWW_AUTHENTICATE: f"{self._authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                        },
                        )
                else:
                    logger.warning("Token aud is not a list or a string")
                    raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=AUTHENTICATE_FAILED_MESSAGE,
                        headers={
                            WWW_AUTHENTICATE: f"{self._authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=error_detail)}"
                        },
                    )
                # Expiration - Check presence, time validity
                exp = decodedToken.get("exp")
                if exp is None:
                    logger.warning("exp is not present in token")
                    raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=AUTHENTICATE_FAILED_MESSAGE,
                        headers={
                            WWW_AUTHENTICATE: f"{self._authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                        },
                    )
                exp = float(exp)
                if exp < datetime.datetime.now().timestamp():
                    error_detail="Token is expired"
                    logger.warning(error_detail)
                    raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=error_detail,
                        headers={
                            WWW_AUTHENTICATE: f"{self._authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=error_detail)}"
                        },
                    )
                # Time at which the JWT was issued - Check presence, not in future
                iat = decodedToken.get("iat")
                if iat is None:
                    logger.warning("iat is not present in token")
                    raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=AUTHENTICATE_FAILED_MESSAGE,
                        headers={
                            WWW_AUTHENTICATE: f"{self._authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=error_detail)}"
                        },
                    )
                iat = float(iat)
                if iat > datetime.datetime.now().timestamp():
                    logger.warning("Token iat is in future")
                    raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=AUTHENTICATE_FAILED_MESSAGE,
                        headers={
                            WWW_AUTHENTICATE: f"{self._authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                        },
                    )
                # sip_id_clim - Check presence, type, validity
                sip_id_clim = decodedToken.get(self._config.keycloak.sip_id_clim)
                if sip_id_clim is None:
                    logger.warning(
                        f"{self._config.keycloak.sip_id_clim} is not present in token"
                    )
                    raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=AUTHENTICATE_FAILED_MESSAGE,
                        headers={
                            WWW_AUTHENTICATE: f"{self._authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                        },
                    )
                if type(sip_id_clim) is not str:
                    logger.warning(
                        f"Token {self._config.keycloak.sip_id_clim} is not a string"
                    )
                    raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=AUTHENTICATE_FAILED_MESSAGE,
                        headers={
                            WWW_AUTHENTICATE: f"{self._authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=error_detail)}"
                        },
                    )
                if not fieldsUtils.checkSIPUserURI(sip_id_clim):
                    logger.warning(
                        f"Token {self._config.keycloak.sip_id_clim} is not a valid sip URI"
                    )
                    raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=AUTHENTICATE_FAILED_MESSAGE,
                        headers={
                            WWW_AUTHENTICATE: f"{self._authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=error_detail)}"
                        },
                    )

                # --- Return the token
                return decodedToken
            except HTTPCCMPException as e:
                raise e
            except HTTPException as e:
                raise e
            except Exception as e:
                raise (HTTPCCMPException if isCCMPRequest else HTTPException)(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail=str(e),
                        headers={
                            WWW_AUTHENTICATE: f"{self._authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=str(e))}"
                        },
                )

        return callback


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
            f"Request does not have the content-type header to 'application/ccmp+xml'; received: '{content_type}'"
        )
        raise HTTPException(
            400, "Invalid header : 'Content-type' must be 'application/ccmp+xml'"
        )
    pass
