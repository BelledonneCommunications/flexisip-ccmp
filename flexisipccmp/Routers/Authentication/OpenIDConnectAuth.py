# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later


import asyncio
import datetime
import logging
import re
import cryptography
import jwt
import pytz
import requests
from typing import Annotated, Union
from fastapi import Depends, HTTPException
from fastapi.security import OpenIdConnect
from starlette import status
from flexisipccmp.Routers.dependencies import get_request_domain, get_request_username
from flexisipccmp.Utils.ConfigUtils import config
from flexisipccmp.Utils.FieldsUtils import fieldsUtils
from flexisipccmp.Routers.Authentication.AuthMethod import AuthMethod
from flexisipccmp.customExceptions import UpdateCertsException

logger = logging.getLogger(__name__)

AUTHENTICATE_FAILED_MESSAGE = "Authenticate failed"
AUTHORIZATION_BEARER_HEADER_REGEXP = r"Bearer\s([\w-]*\.[\w-]*\.[\w-]*)"
INVALID_TOKEN_ERROR = 'error="invalid_token"'
ERROR_DESCRIPTION_TO_FORMAT = 'error_description="{description}"'


class OpenIDConnectAuth(AuthMethod):
    tokenURL: str
    isseurURL: str
    certs: dict[str, str] = {}
    started: bool = False
    forceUpdateCertsEvent: asyncio.Event
    certsUpdatedEvent: asyncio.Event
    authenticate_failed_minimal_header: str
    realm_name: str
    openid_connect_dependency: OpenIdConnect
    certs_uri: str
    update_certs_time: float
    update_certs_error_time: float
    audience: str
    sip_id_clim: str

    def __init__(self) -> None:
        logger.debug("Create a OAuth2Auth")
        super().__init__()
        if config.open_id_connect is None:
            logger.error(
                "Try to create authenticate dependency but config of openID Connect is none"
            )
            raise Exception(
                "Try to create authenticate dependency but config of openID Connect is none"
            )

        # Retrieve information from well-known
        server_url = config.open_id_connect.server_url
        if server_url.endswith("/"):
            server_url = server_url[:-1]
        well_know = requests.get(
            f"{server_url}/realms/{config.open_id_connect.realm_name}/.well-known/openid-configuration"
        ).json()
        if (
            not well_know
            or not isinstance(well_know, dict)
            or not well_know.get("token_endpoint")
            or not isinstance(well_know.get("token_endpoint"), str)
            or not well_know.get("issuer")
            or not isinstance(well_know.get("issuer"), str)
            or not well_know.get("jwks_uri")
            or not isinstance(well_know.get("jwks_uri"), str)
        ):
            logger.error(
                "Well_know of openID Connect '%s' is not a validate instance", well_know
            )
            self.instance = None
            raise Exception(
                f"Well_know of openID Connect {well_know} is not a validate instance"
            )
        self.tokenURL = well_know["token_endpoint"]
        self.issuerURL = well_know["issuer"]
        self.certs_uri = well_know["jwks_uri"]
        self.authenticate_failed_minimal_header = (
            f'Bearer realm="{config.open_id_connect.realm_name}"'
        )
        self.realm_name = config.open_id_connect.realm_name
        self.update_certs_time = config.open_id_connect.update_certs_time
        self.update_certs_error_time = config.open_id_connect.update_certs_error_time
        self.audience = config.open_id_connect.audience
        self.sip_id_clim = config.open_id_connect.sip_id_clim

        self.openid_connect_dependency = OpenIdConnect(
            openIdConnectUrl=config.open_id_connect.server_url, auto_error=False
        )

    def start(self):
        """
        Start the task to update the certs
        """
        logger.debug("Start OpenID Connect certs update")
        if not self.started:
            self.started = True
            self.forceUpdateCertsEvent = asyncio.Event()
            self.certsUpdatedEvent = asyncio.Event()
            asyncio.create_task(self.update_certs_task())

    def get_www_authenticate(self):
        return f'Bearer realm="{self.realm_name}"'

    def updateCerts(self) -> None:
        """Update the certs from the OpenID Connect server.
        If a certificate is invalid, ignore it.

        Raises:
            UpdateCertsException: if response from OpenID Connect server is not OK or if content does not match {"keys": [...]}cription_
            Exception: if an exception occurred in treatment
        """
        logger.info("Update OpenID Connect certs")
        try:
            # Check the certs object
            newCerts = requests.get(self.certs_uri).json()
            if not isinstance(newCerts, dict):
                logger.error("Certs obtained from OpenID Connect are not a dictionary")
                raise UpdateCertsException()
            keys = newCerts.get("keys")
            if not isinstance(keys, list):
                logger.error("Certs['keys'] obtained from OpenID Connect is not a list")
                raise UpdateCertsException()
            self.certs.clear()
            for key in keys:
                # Read all certs, ignore them if they have an error
                if not isinstance(key, dict):
                    logger.warning("Certs['keys'] key '%s' is not a dict", key)
                    continue
                kid = key.get("kid")
                if not kid or not isinstance(kid, str):
                    logger.warning(
                        "Certs['keys'] key 'kid' attribute is not a str: '%s'", key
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
                        "Certs['keys'] key 'x5c' attribute is not a non-empty list of str : '%s'",
                        key,
                    )
                    continue
                if key.get("use") != "sig":
                    logger.warning(
                        "Certs['keys'] key 'use' attribute does not have the value 'sig': '%s'",
                        key,
                    )
                    continue
                x5cValue = x5c[0]
                try:
                    decoded_cert = cryptography.x509.load_pem_x509_certificate(
                        f"-----BEGIN CERTIFICATE-----\n{x5cValue}\n-----END CERTIFICATE-----".encode()
                    )
                except ValueError:  # Raise if can not decode certificate
                    logger.warning(
                        "Certs['keys'] key 'x5c' attribute could not be decoded: '%s'",
                        x5cValue,
                    )
                    continue
                except Exception as e:
                    raise e
                utc = pytz.UTC
                # Check validity of certificate
                datetime_now_utc = datetime.datetime.now(tz=utc)
                if decoded_cert.not_valid_after_utc < datetime_now_utc:
                    logger.warning(
                        "Cert ['keys'] key 'x5c' attribute is not valid : '%s' >= '%s'",
                        decoded_cert.not_valid_after_utc,
                        datetime_now_utc,
                    )
                    continue
                self.certs[kid] = x5cValue
            logger.info("New certs : '%s'", self.certs)
        except requests.exceptions.RequestException as exc:  # Raise when could not get the certificates from the OpenID Connect server
            logger.warning("Could not update certs")
            self.certs = self.get_valid_certs(self.certs)
            raise UpdateCertsException() from exc
        except Exception as e:
            raise e

    async def update_certs_task(self) -> None:
        """
        Task that update the certs following those conditions:
        - forceUpdateCertsEvent event catch: update immediately
        - Previous update failed: wait self.update_certs_error_time minutes before a new update
        - Previous update success: wait self.update_certs_time minutes before a new update

        Raises:
            Exception: if a exception, except UpdateCertsException and asyncio.TimeoutError occurred during treatment
        """
        logger.debug("Run update OpenID Connect certs")
        while self.started:
            logger.debug("Try to retrieve certs")
            self.forceUpdateCertsEvent.clear()
            wait_timer = float(self.update_certs_time) * 60
            try:
                self.updateCerts()
            except UpdateCertsException:
                logger.warning("Certs have not been updated")
                wait_timer = float(self.update_certs_error_time) * 60
            else:
                logger.info("Certs have been updated")
                wait_timer = float(self.update_certs_time) * 60
            finally:
                self.certsUpdatedEvent.clear()
                self.certsUpdatedEvent.set()
            try:
                await asyncio.wait_for(self.forceUpdateCertsEvent.wait(), wait_timer)
            except asyncio.TimeoutError:
                logger.debug("Update certs after timeout")
            except Exception as e:
                raise e
            else:
                logger.debug("Update certs after forcing event")

    def get_valid_certs(self, certs: dict[str, str]) -> dict[str, str]:
        """Check validity for each certificate and return those that are still valid

        Args:
            certs (dict[str, str]): A dict of the certs to check

        Raises:
            Exception: If an Exception occurred in process

        Returns:
            dict[str, str]: The dict with only tha non-expired certs
        """
        res: dict[str, str] = {**certs}
        try:
            for key, cert in res.items():
                decoded_cert = cryptography.x509.load_pem_x509_certificate(
                    f"-----BEGIN CERTIFICATE-----\n{cert}\n-----END CERTIFICATE-----".encode()
                )
                utc = pytz.UTC
                if decoded_cert.not_valid_after < datetime.datetime.now(tz=utc):
                    res.pop(key)
            return res
        except Exception as e:
            raise e

    async def getCertForKID(self, kid: str) -> Union[str, None]:
        """
        Get the certificate for a kid in the cache
        If not found, reload the cache one time

        Args:
            kid (str): The kid of the certificate

        Returns:
            Union[str,None]: The certificate if the kid exist, None otherwise
        """
        logger.debug("Get cert for kid '%s'", kid)
        entry = self.certs.get(kid)
        if entry is None:
            logger.info("Could not find certs for '%s', reload certs", kid)
            try:
                self.forceUpdateCertsEvent.clear()
                self.forceUpdateCertsEvent.set()
                await asyncio.wait_for(self.certsUpdatedEvent.wait(), 30)
                self.certsUpdatedEvent.clear()
                entry = self.certs.get(kid)
                if entry is None:
                    logger.warning(
                        "Could not find certs for '%s' even after reloading certs", kid
                    )
                    return None
            except Exception as e:
                raise e
        cert = f"-----BEGIN CERTIFICATE-----\n{entry}\n-----END CERTIFICATE-----"
        logger.debug("Founded cert : '%s'", cert)
        return cert

    def get_auth_dependency(self):
        """
        Create an async callback to check the authentication and return the token if correct

        Returns:
            The callback function
        """

        async def auth_dependency(
            authorization: Annotated[str, Depends(self.openid_connect_dependency)],
            request_username: str = Depends(get_request_username),
            request_domain: str = Depends(get_request_domain),
        ) -> tuple[str, str]:
            """Check and return the credential of a request.

            Args:
                token (str): The authorization tocken
                request_username (str, optional): The username  of user founded in request. Defaults to Depends(get_request_username).
                request_domain (str, optional): The domain of user founded in request. Defaults to Depends(get_request_domain).

            Raises:
                HTTPException: If credential is invalid

            Returns:
                tuple[str, str]: Tuple with (username, domain)
            """
            try:
                # Check if token is not none
                if authorization is None:
                    logger.warning("Could not get Authorization from request")
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        headers={
                            "WWW-Authenticate": f"{self.authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                        },
                    )
                token = re.match(AUTHORIZATION_BEARER_HEADER_REGEXP, authorization)
                if token is None:
                    logger.warning("Could not extract toker from authorization")
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        headers={
                            "WWW-Authenticate": f"{self.authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                        },
                    )
                token = token.group(1)
                try:
                    decoded_token = jwt.api_jwt.decode_complete(
                        token, algorithms=["RS256"], options={"verify_signature": False}
                    )
                except Exception as e:
                    logger.warning(e)
                    raise e
                logger.debug(decoded_token)

                # --- Check token validity - cf https://openid.net/specs/openid-connect-core-1_0.html#TokenEndpoint
                # Issuer Identifier - Check presence, type, value
                iss = decoded_token["payload"].get("iss")
                if iss is None:
                    logger.warning("iss is not present in token")
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        headers={
                            "WWW-Authenticate": f"{self.authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                        },
                    )
                if type(iss) is not str:
                    logger.warning("Token iss is not a string")
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        headers={
                            "WWW-Authenticate": f"{self.authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                        },
                    )
                if iss != self.issuerURL:
                    logger.warning(
                        "Token iss does not match with issuer '%s'", self.issuerURL
                    )
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        headers={
                            "WWW-Authenticate": f"{self.authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                        },
                    )
                # Subject Identifier - Check presence, type, ascii char, len
                sub = decoded_token["payload"].get("sub")
                if sub is None:
                    logger.warning("sub is not present in token")
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        headers={
                            "WWW-Authenticate": f"{self.authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                        },
                    )
                if type(sub) is not str:
                    logger.warning("Token sub is not a string")
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        headers={
                            "WWW-Authenticate": f"{self.authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                        },
                    )
                if not sub.isascii():
                    error_detail = "Token sub is not composed only of ascii characters"
                    logger.warning(error_detail)
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=error_detail,
                        headers={
                            "WWW-Authenticate": f"{self.authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=error_detail)}"
                        },
                    )
                if len(sub) > 255:
                    error_detail = "Token sub is not composed only of ascii characters"
                    logger.warning(error_detail)
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=error_detail,
                        headers={
                            "WWW-Authenticate": f"{self.authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=error_detail)}"
                        },
                    )
                # Audience(s) - Check presence, type
                aud = decoded_token["payload"].get("aud")
                if aud is None:
                    error_detail = "aud is not present in token"
                    logger.warning(error_detail)
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=error_detail,
                        headers={
                            "WWW-Authenticate": f"{self.authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=error_detail)}"
                        },
                    )
                if type(aud) is list:
                    if self.audience not in aud:
                        logger.warning("Token aud does not have the audience awaited")
                        raise HTTPException(
                            status_code=status.HTTP_401_UNAUTHORIZED,
                            headers={
                                "WWW-Authenticate": f"{self.authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                            },
                        )
                elif type(aud) is str:
                    if aud != self.audience:
                        logger.warning("Token aud does not equal the audience awaited")
                        raise HTTPException(
                            status_code=status.HTTP_401_UNAUTHORIZED,
                            headers={
                                "WWW-Authenticate": f"{self.authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                            },
                        )
                else:
                    error_detail = "Token aud is not a list or a string"
                    logger.warning(error_detail)
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=error_detail,
                        headers={
                            "WWW-Authenticate": f"{self.authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=error_detail)}"
                        },
                    )
                # Expiration - Check presence, time validity
                exp = decoded_token["payload"].get("exp")
                if exp is None:
                    logger.warning("exp is not present in token")
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        headers={
                            "WWW-Authenticate": f"{self.authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                        },
                    )
                exp = float(exp)
                if exp < datetime.datetime.now().timestamp():
                    error_detail = "Token is expired"
                    logger.warning(error_detail)
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=error_detail,
                        headers={
                            "WWW-Authenticate": f"{self.authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=error_detail)}"
                        },
                    )
                # Time at which the JWT was issued - Check presence, not in future
                iat = decoded_token["payload"].get("iat")
                if iat is None:
                    error_detail = "iat is not present in token"
                    logger.warning(error_detail)
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=error_detail,
                        headers={
                            "WWW-Authenticate": f"{self.authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=error_detail)}"
                        },
                    )
                iat = float(iat)
                if iat > datetime.datetime.now().timestamp():
                    logger.warning("Token iat is in future")
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        headers={
                            "WWW-Authenticate": f"{self.authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                        },
                    )
                # sip_id_clim - Check presence, type, validity
                sip_id_clim = decoded_token["payload"].get(self.sip_id_clim)
                if sip_id_clim is None:
                    logger.warning("'%s' is not present in token", self.sip_id_clim)
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        headers={
                            "WWW-Authenticate": f"{self.authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=AUTHENTICATE_FAILED_MESSAGE)}"
                        },
                    )
                if type(sip_id_clim) is not str:
                    error_detail = f"Token '{self.sip_id_clim}' is not a string"
                    logger.warning(error_detail)
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=error_detail,
                        headers={
                            "WWW-Authenticate": f"{self.authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=error_detail)}"
                        },
                    )
                if not fieldsUtils.checkSIPUserURI(sip_id_clim):
                    error_detail = f"Token '{self.sip_id_clim}' is not a valid sip URI"
                    logger.warning(error_detail)
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail=error_detail,
                        headers={
                            "WWW-Authenticate": f"{self.authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=error_detail)}"
                        },
                    )

                if (
                    fieldsUtils.getUsernameFromSIPUserURI(sip_id_clim)
                    != request_username
                    or fieldsUtils.getDomainFromSIPUserURI(sip_id_clim)
                    != request_domain
                ):
                    logger.warning(
                        "Username or domain from authentication '%s', '%s' does not match with does not match with the sip confUserID '%s'",
                        request_username,
                        request_domain,
                        sip_id_clim,
                    )
                    raise HTTPException(
                        detail=f"Invalid user authenticate with the user '{request_username}@{request_domain}'",
                        status_code=400,
                    )

                # --- Return the username
                return (
                    fieldsUtils.getUsernameFromSIPUserURI(sip_id_clim),
                    fieldsUtils.getDomainFromSIPUserURI(sip_id_clim),
                )
            except HTTPException as e:
                raise e
            except Exception as e:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail=str(e),
                    headers={
                        "WWW-Authenticate": f"{self.authenticate_failed_minimal_header}, {INVALID_TOKEN_ERROR}, {ERROR_DESCRIPTION_TO_FORMAT.format(description=str(e))}"
                    },
                ) from e

        return auth_dependency
