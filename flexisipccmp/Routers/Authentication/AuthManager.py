# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import logging
from threading import Lock
from typing import Callable, Union
from flexisipccmp.Routers.Authentication.AuthMethod import AuthMethod
from flexisipccmp.Routers.Authentication.DigestAuth import DigestAuth
from flexisipccmp.Routers.Authentication.NoAuth import NoAuth
from flexisipccmp.Routers.Authentication.OpenIDConnectAuth import OpenIDConnectAuth
from flexisipccmp.Utils.ConfigUtils import config, AuthenticationTypeEnum

logger = logging.getLogger(__name__)


class AuthManager:
    """
    Singleton class to manage authentication
    """

    _instance = None
    _lock: Lock = Lock()
    _authMethod: AuthMethod

    def __new__(cls):
        logger.debug("Create a new AuthManager")
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(AuthManager, cls).__new__(cls)
                # Initialization
                if (
                    config.flexisipCCMP.auth_type is None
                    or config.flexisipCCMP.auth_type == ""
                ):
                    cls._authMethod = NoAuth()
                elif config.flexisipCCMP.auth_type == AuthenticationTypeEnum.Digest:
                    cls._authMethod = DigestAuth()
                elif (
                    config.flexisipCCMP.auth_type
                    == AuthenticationTypeEnum.OpenIDConnect
                ):
                    cls._authMethod = OpenIDConnectAuth()
                else:
                    raise Exception(
                        f"Could not resolve auth_type: '{config.flexisipCCMP.auth_type}'"
                    )

        return cls._instance

    def start(self):
        """
        Start task if authMethod has a start method
        """
        if hasattr(self._authMethod, "start"):
            self._authMethod.start()

    def get_auth_dependency(self) -> Callable[[], Union[tuple[str], None]]:
        """
        Get the auth dependency

        Returns:
            Callable[[], Union[tuple[str], None]: The auth dependency to use
        """
        return self._authMethod.get_auth_dependency()
