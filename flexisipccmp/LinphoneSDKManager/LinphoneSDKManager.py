# Copyright (C) 2010-2024 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import linphone
import os
import logging
from threading import Lock
from flexisipccmp.Utils.ConfigUtils import AppConfig
from flexisipccmp.LinphoneSDKManager.LinphoneCoreManager import SDKCoreManager

logger = logging.getLogger(__name__)


class SDKManager:
    """
    Class to manage the SDK.
    It creates a factory and a logging service, an allow to create as core manager as we want
    """

    _instance = None
    _lock: Lock = Lock()

    def __del__(self):
        logger.debug("Destroy SDK Manager")

    def __init__(self, config: AppConfig):
        logger.info("Initialize a new SDKManager")
        self._factory = linphone.Factory.get()
        if config.conferenceServer.use_local_conference_database and config.conferenceServer.local_database_path:
            self._factory.set_data_dir( config.conferenceServer.local_database_path)
        self._logging_service = None
        self._path = config.path
        self._started = False
        self._updated_by_remote = False
        self._config = config

        # config_file = self._path + "/linphonerc"
        self._factory_config = self._factory.create_config(None)

        # Use db conference scheduler to create conference
        self._factory_config.set_int(
            "conference_scheduling", "protocol", linphone.ConferenceSchedulerType.ConferenceSchedulerTypeDB
        )
        # Use an external mysql database
        if self._config.conferenceServer.use_local_conference_database == False:
            self._factory_config.set_string(
                "storage",
                "uri",
                self._config.conferenceServer.conference_database,
            )
            self._factory_config.set_string("storage", "backend", "mysql")
        # Unbind some unused ports
        self._factory_config.set_int("sip", "sip_port", -2)
        self._factory_config.set_int("sip", "sip_tcp_port", -2)
        self._factory_config.set_int("sip", "sip_well_known_port", -2)
        self._factory_config.set_int("sip", "sip_tls_well_known_port", -2)

        # Enable logs and choose where to store them (creates directory if needed)
        logger.debug("Set the logs")
        logpath = self._config.flexisipCCMP.log_path
        if not os.path.isdir(logpath):
            os.makedirs(logpath)

        self._factory.set_log_collection_path(logpath)
        self._factory.enable_log_collection(linphone.LogCollectionStateEnabled)

        # Enable Core's logging service, will be used to add logs to SDK log file
        self._logging_service = linphone.LoggingService.get()
        self._logging_service.domain = "flexisip-ccmp"
        if config.flexisipCCMP.sdk_log_level == logging.CRITICAL:
            logLevel = linphone.LogLevel.LogLevelFatal
        elif config.flexisipCCMP.sdk_log_level == logging.ERROR:
            logLevel = linphone.LogLevel.LogLevelError
        elif config.flexisipCCMP.sdk_log_level == logging.WARNING:
            logLevel = linphone.LogLevel.LogLevelWarning
        elif config.flexisipCCMP.sdk_log_level == logging.INFO:
            logLevel = linphone.LogLevel.LogLevelTrace
        elif config.flexisipCCMP.sdk_log_level == logging.DEBUG:
            logLevel = linphone.LogLevel.LogLevelDebug
        else:
            logLevel = linphone.LogLevel.LogLevelDebug

        # Enable Core's logging service, will be used to add logs to SDK log file
        self._logging_service.set_log_level(logLevel)

        # Create a core manager
        logger.debug("Create a core manager")
        self._coreManagerDict: dict[str, SDKCoreManager] = {}
        self.createSDKCoreManager("coreManager")
        logger.info("New SDKManager created")

    def createSDKCoreManager(self, key: str):
        """
        Create and store a new core manager from the factory

        Parameters:
        - key : The key to get the core manager
        """
        logger.info(f"Create a new core manager with the key '{key}'")
        factory = self._factory
        coreManager = SDKCoreManager(factory, self._factory_config, self._config)
        self._coreManagerDict[key] = coreManager
        logger.info(f"New dict of core manager contains : {self._coreManagerDict.keys()}")

    def getCoreManager(self, key: str) -> SDKCoreManager:
        """
        Return a core manager defined by a key

        Parameters:
        - key : The key to get the core manager

        Return: The core manager
        """
        logger.debug(f"Get the core manager with the key {key}")
        return self._coreManagerDict[key]

    def stopCoreManagers(self) -> None:
        """
        Stop all core managers
        """
        logger.info("Stop all core managers")
        for core in self._coreManagerDict.values():
            core.stop()
