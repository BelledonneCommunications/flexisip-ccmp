# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import base64
from hashlib import md5, sha256
import hmac
import logging
import re
import secrets
import time
import asyncio
from typing import Any
from fastapi import Depends, HTTPException, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPDigest
from flexisipccmp.Routers.Authentication.AuthMethod import AuthMethod
from flexisipccmp.Routers.dependencies import (
    get_request_domain,
    get_request_method,
    get_request_url,
    get_request_username,
)
from flexisipccmp.Utils.ConfigUtils import DigestConfig, config
from flexisipccmp.Utils.MySQLConnector import MySQLConnector

logger = logging.getLogger(__name__)

AUTHENTICATE_FAILED_MESSAGE = "Authenticate failed"
WWW_AUTHENTICATE = "WWW-Authenticate"
NONCE_VALIDITY_SECONDS = 3600
POSSIBLE_ALGORITHM = ["MD5", "SHA-256"]
POSSIBLE_QOP = "auth"
NONCE_COUNT_REGEXP = r"^[0-9a-fA-F]{8}$"
NONCE_CHECK_INTERVAL = 600  # 10min


class DigestAuth(AuthMethod):
    """
    Limitation : Does not share secret_key, opaque and nonce
    """

    secret_key: str  # Secret key to sign none/opaque
    opaque: str
    security: Any
    algos = {"MD5": md5, "SHA-256": sha256}
    nonce_set: set[str]  # Nonce set
    nonce_count_dict: dict[
        str, int
    ]  # Nonce count dict with key=nonce, value=nonce_usage
    nonce_cleaning_task: asyncio.TimerHandle
    digestConfig: DigestConfig

    def __init__(self):
        logger.debug("Create a new DigestAuth")
        super().__init__()

        # --- Check config
        if config.digest is None:
            raise EnvironmentError("Could not create a DigestAuth if config is none")
        logger.info(config.digest.available_algorithms)
        if len(config.digest.available_algorithms) == 0:
            raise EnvironmentError(
                "Could not create a DigestAuth if no algorithm is chosen"
            )
        for algo in config.digest.available_algorithms:
            if algo not in POSSIBLE_ALGORITHM:
                raise EnvironmentError(
                    f"DigestAuth could not have algorithm '{algo}', possible algorithm : {POSSIBLE_ALGORITHM}"
                )

        # Generate the secret key and opaque
        self.secret_key = str(secrets.randbits(16))
        logger.info("Secret key generated for digest auth : '%s'", self.secret_key)
        self.opaque = base64.b64encode(
            hmac.digest(self.secret_key.encode(), b"opaque", sha256)
        ).decode()
        logger.info("Opaque generated for digest auth : '%s'", self.opaque)

        self.nonce_set = set()
        self.nonce_count_dict = {}

        self.security = Security(HTTPDigest(auto_error=False))

        # Create the cleaning nonce interval loop
        loop = asyncio.get_running_loop()

        def cleaning_nonce_callback():
            self.check_all_nonces_validity()
            self.nonce_cleaning_task = loop.call_later(
                NONCE_CHECK_INTERVAL, cleaning_nonce_callback
            )

        self.nonce_cleaning_task = loop.call_later(
            NONCE_CHECK_INTERVAL, cleaning_nonce_callback
        )

        # Retrieve values from conf
        self.digestConfig = config.digest

    def __del__(self):
        logger.debug("Destroy DigestAuth")
        self.nonce_cleaning_task.cancel()

    def get_www_authenticate(self, user: str, stale: bool = False) -> str:
        """
        Generate a www_authenticate header

        Args:

            user (str): The associated user to the www-authenticate (username@domain)
            stale (bool, optional): need to add stale parameter in credentials. Defaults to False.

        Returns:
            str: value of the www-authenticate header
        """
        challenges = []
        for algorithm in self.digestConfig.available_algorithms:
            challenges.append(
                f'Digest realm="{self.digestConfig.realm_name}", nonce="{self.generate_nonce(user)}", qop="{POSSIBLE_QOP}", opaque="{self.opaque}", algorithm="{algorithm}"{", stale=true" if stale is True else ""}'
            )
        return ", ".join(challenges)

    # Example from https://www.rfc-editor.org/rfc/rfc2617#section-3.2.1 without using ETag
    def generate_nonce(self, user: str) -> str:
        """
        Generate a new nonce for a user and save it
        Use the example from https://www.rfc-editor.org/rfc/rfc7616#section-3.3 by replacing ETag header with user

        Args:
            user (str): The user on witch associate the nonce (username@domain)

        Returns:
            str: the generated nonce
        """
        current_timestamp = str(time.time())
        hash_md5 = md5(
            f"{current_timestamp}:{user}:{self.secret_key}".encode(encoding="utf-8")
        ).hexdigest()
        nonce = base64.b64encode(
            f"{current_timestamp} {hash_md5}".encode(encoding="utf-8")
        ).decode(encoding="utf-8")
        self.nonce_set.add(nonce)
        self.nonce_count_dict.update({nonce: 0})
        return nonce

    def check_nonce(self, nonce: str, user: str) -> bool:
        """
        Check a nonce

        Args:
            nonce (str): The nonce to check
            user (str): The associated user (username@domain)

        Returns:
            bool: True if nonce is valid, False otherwise
        """
        logger.debug("Check the nonce '%s' for the user '%s'", nonce, user)
        try:
            # Check nonce exist
            if nonce not in self.nonce_set:
                logger.warning("Could not find nonce '%s'")
                return False

            # Decode Nonce
            decoded_nonce = base64.b64decode(nonce, validate=True).decode(
                encoding="utf-8"
            )

            # Extract timestamp and hash
            if decoded_nonce.count(" ") != 1:
                logger.warning("Decoded nonce '%s' does not have 2 part", nonce)
                return False
            timestamp, hash_md5 = decoded_nonce.split(" ")
            timestamp = float(timestamp)

            # Check timestamp validity
            currentTimestamp = time.time()
            if (
                timestamp > currentTimestamp
                or timestamp < currentTimestamp - NONCE_VALIDITY_SECONDS
            ):
                logger.warning(
                    "Decoded nonce '%s' does not have a valid timestamp", nonce
                )
                return False

            # Check hash created with timestamp
            expectedHash = md5(
                f"{timestamp}:{user}:{self.secret_key}".encode(encoding="utf-8")
            ).hexdigest()
            if hash_md5 != expectedHash:
                logger.warning("Decoded nonce '%s' does not have a correct hash", nonce)
                return False

            return True

        except Exception:
            return False

    def check_nonce_count(self, nonce_count: str, nonce: str) -> bool:
        """
        Check the nonce_count of a given nonce

        Args:
            nonce_count (str): a 8 digit hexadecimal count
            nonce (str): a valid nonce (should have been checked before with check_nonce)

        Returns:
            bool: True if nonce_count is valid, False otherwise
        """
        logger.debug("Check nonce count '%s' for the nonce '%s'", nonce_count, nonce)

        # Check nonce_count with regexp
        if not re.match(NONCE_COUNT_REGEXP, nonce_count):
            logger.warning("Nonce count '%s' is not a 8 digit hexadecimal value")
            return False

        # Convert nonce_count from hex to decimal
        nonce_count_decimal = int(nonce_count, 16)

        # Retrieve actual nonce count
        actual_nonce_count = self.nonce_count_dict.get(nonce)
        if actual_nonce_count is None:
            logger.warning("Could not find nonce count for nonce '%s'", nonce)
            return False

        # Check max limit if set
        if (
            self.digestConfig.max_nonce_usage is not None
            and nonce_count_decimal > self.digestConfig.max_nonce_usage
        ):
            logger.warning(
                "Could not use nonce '%s' again, max count usage : '%s'",
                nonce,
                self.digestConfig.max_nonce_usage,
            )
            return False

        # Check nonce_count value
        if nonce_count_decimal != actual_nonce_count + 1:
            logger.warning(
                "Expect nonce count of '%s', submitted '%s'",
                actual_nonce_count + 1,
                nonce_count_decimal,
            )
            return False

        return True

    def increase_nonce_count(self, nonce: str) -> None:
        """
        Increase the nonce count of a specified nonce

        Args:
            nonce (str): The nonce on witch increase nonce count
        """
        actual_nonce_count = self.nonce_count_dict.get(nonce)
        if actual_nonce_count is not None:
            self.nonce_count_dict.update({nonce: actual_nonce_count + 1})

    def check_all_nonces_validity(self):
        """
        Remove all nonce that are too old
        """
        logger.info("Start removing too old nonce")
        currentTimestamp = time.time()

        too_old_nonce_count = 0
        new_nonce_set = (
            set()
        )  # Use a new nonce set cause can't delete element in set durring iteration
        for nonce in self.nonce_set:
            # Decode Nonce
            decoded_nonce = base64.b64decode(nonce, validate=True).decode(
                encoding="utf-8"
            )

            # Extract timestamp
            timestamp = float(decoded_nonce.split(" ")[0])

            # Check timestamp validity
            if timestamp < currentTimestamp - NONCE_VALIDITY_SECONDS:
                if nonce in self.nonce_count_dict:
                    del self.nonce_count_dict[nonce]
                too_old_nonce_count += 1
            else:
                new_nonce_set.add(nonce)
        self.nonce_set = new_nonce_set

        logger.info("%s nonces removed", too_old_nonce_count)

    def get_auth_dependency(self):
        async def callback(
            credentials: HTTPAuthorizationCredentials = self.security,
            request_uri: str = Depends(get_request_url),
            request_method: str = Depends(get_request_method),
            request_username: str = Depends(get_request_username),
            request_domain: str = Depends(get_request_domain),
        ):
            user = f"{request_username}@{request_domain}"
            try:
                logger.info(
                    "Check HTTP credentials for digest auth '%s' on %s %s for user '%s'",
                    credentials,
                    request_method,
                    request_uri,
                    user,
                )
                # Check if credentials is not none
                if credentials is None:
                    logger.warning("Digest check error - Credentials are None")
                    raise HTTPException(status_code=401)

                # Retrieve parameters from Authorization
                auth_data = dict(
                    item.strip().replace('"', "").replace("'", "").split("=", 1)
                    for item in credentials.credentials.split(",")
                )

                # Check URI
                auth_data_uri = auth_data.get("uri")
                if auth_data_uri is None:
                    logger.warning("Digest check error - URI not present")
                    raise HTTPException(status_code=401)

                # Check username
                auth_data_username = auth_data.get("username")
                if auth_data_username is None or auth_data_username != request_username:
                    logger.warning(
                        "Digest check error - username not present or does not march with the one find in request"
                    )
                    raise HTTPException(status_code=401)

                # Check realm
                auth_data_realm = auth_data.get("realm")
                if (
                    auth_data_realm is None
                    or auth_data_realm != self.digestConfig.realm_name
                ):
                    logger.warning("Digest check error - realm not present or invalid")
                    raise HTTPException(status_code=401)

                # Check algorithm
                auth_data_algorithm = auth_data.get("algorithm")
                if (
                    auth_data_algorithm is None
                    or auth_data_algorithm not in POSSIBLE_ALGORITHM
                ):
                    logger.warning(
                        "Digest check error - algorithm not present or invalid"
                    )
                    raise HTTPException(status_code=401)

                # Check Opaque
                auth_data_opaque = auth_data.get("opaque")
                if auth_data_opaque is None or auth_data_opaque != self.opaque:
                    logger.warning("Digest check error - Opaque not present or invalid")
                    raise HTTPException(status_code=401)

                # Check qop
                auth_data_qop = auth_data.get("qop")
                if auth_data_qop is None or auth_data_qop != POSSIBLE_QOP:
                    logger.warning("Digest check error - qop not present or invalid")
                    raise HTTPException(status_code=401)

                # Check cnonce
                auth_data_cnonce = auth_data.get("cnonce")
                if auth_data_cnonce is None:
                    logger.warning("Digest check error - cnonce not present")
                    raise HTTPException(status_code=401)

                # Check Nonce
                auth_data_nonce = auth_data.get("nonce")
                if (
                    auth_data_nonce is None
                    or self.check_nonce(auth_data_nonce, user) is False
                ):
                    logger.warning("Digest check error - Nonce not present or invalid")
                    raise HTTPException(
                        status_code=401,
                        headers={
                            WWW_AUTHENTICATE: self.get_www_authenticate(user, True)
                        },
                    )

                # Check nonce_count
                auth_data_nc = auth_data.get("nc")
                if (
                    auth_data_nc is None
                    or self.check_nonce_count(auth_data_nc, auth_data_nonce) is False
                ):
                    logger.warning(
                        "Digest check error - nonce_count not present or invalid"
                    )
                    raise HTTPException(
                        status_code=401,
                        headers={
                            WWW_AUTHENTICATE: self.get_www_authenticate(user, True)
                        },
                    )

                # Check Response
                # 1. Check no field is missing
                if auth_data.get("response") is None:
                    logger.warning("Digest check error - response not present'")
                    raise HTTPException(status_code=401)
                # 2. Found the HA1 with the same algorithm
                mysqlConnector = MySQLConnector(
                    user=self.digestConfig.bdd_user,
                    password=self.digestConfig.bdd_password,
                    database=self.digestConfig.bdd_db,
                    host=self.digestConfig.bdd_host,
                    port=self.digestConfig.bdd_port,
                )
                queryResult = mysqlConnector.executeQuery(
                    self.digestConfig.bdd_password_request,
                    username=request_username,
                    domain=request_domain,
                )
                ha1 = None
                plain_password = None
                for password, algorithm in queryResult:
                    if auth_data_algorithm == algorithm:
                        ha1 = password
                        break
                    elif algorithm == "CLRTXT":
                        plain_password = password
                if ha1 is None and plain_password is None:
                    logger.warning(
                        "Could not find HA1 or CLRTXT for the user '%s' in domain '%s' with algorithm '%s'",
                        request_username,
                        request_domain,
                        auth_data_algorithm,
                    )
                    raise HTTPException(status_code=401)
                if ha1 is None:
                    ha1 = self.algos[auth_data_algorithm](
                        f"{auth_data_username}:{auth_data_realm}:{plain_password}".encode(
                            encoding="utf-8"
                        )
                    ).hexdigest()
                    logger.debug("Generate ha1 from plain text password %s", ha1)
                # 3. Generate the expected response
                try:
                    ha2 = self.algos[auth_data_algorithm](
                        f"{request_method}:{auth_data_uri}".encode(encoding="utf-8")
                    ).hexdigest()
                    logger.debug("Generate ha2 %s", ha2)
                    # response = algo(HA1:nonce:nonceCount:cnonce:qop:HA2)
                    expected_response = self.algos[auth_data_algorithm](
                        f"{ha1}:{auth_data.get('nonce')}:{auth_data.get('nc')}:{auth_data.get('cnonce')}:{auth_data.get('qop')}:{ha2}".encode(
                            encoding="utf-8"
                        )
                    ).hexdigest()
                except KeyError as exc:
                    logger.warning(
                        "Digest check error - Could not find the '%s' algo to calculate ha2 and response",
                        auth_data_algorithm,
                    )
                    raise HTTPException(status_code=401) from exc
                # 4. Check if responses are the same
                auth_data_response = auth_data.get("response")
                if auth_data_response != expected_response:
                    logger.warning(
                        "Digest check error - response `%s` is not the same that the one calculate '%s'",
                        auth_data_response,
                        expected_response,
                    )
                    raise HTTPException(status_code=401)
                self.increase_nonce_count(auth_data_nonce)
                return (request_username, request_domain)
            except HTTPException as exc:
                if exc.headers is None:
                    exc.headers = {}
                if exc.headers.get(WWW_AUTHENTICATE) is None:
                    exc.headers.update(
                        {WWW_AUTHENTICATE: self.get_www_authenticate(user)}
                    )
                raise exc

        return callback
