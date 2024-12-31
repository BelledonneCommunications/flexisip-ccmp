# Copyright (C) 2010-2024 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

from dataclasses import dataclass
import configparser
import logging
from typing import Union

logger = logging.getLogger(__name__)


@dataclass
class CCMPBackendConfig:
    enable_authentication: bool
    log_path: str
    log_level: int
    sdk_log_level: int
    use_json_endpoints: bool
    use_xml_endpoints: bool


@dataclass
class ConferenceServerConfig:
    use_local_conference_database: bool
    lime_server_url: str
    conference_focus_user: str
    conference_focus_server_domain: str
    local_database_path: Union[str, None]
    conference_database: str


@dataclass
class KeycloakConfig:
    server_url: str
    client_id: str
    realm_name: str
    update_certs_time: float
    update_certs_error_time: float
    sip_id_clim: str
    audience: str

@dataclass
class UriHandlerConfig:
    uri_handler_url: Union[str, None]


@dataclass
class AppConfig:
    path: str
    flexisipCCMP: CCMPBackendConfig
    conferenceServer: ConferenceServerConfig
    keycloak: Union[KeycloakConfig, None]
    uriHandler: Union[UriHandlerConfig, None]


CONFIG_FILE_NAME = "flexisipCCMP.conf"

ERROR_FIND_SECTION = "Error while loading config : could not find '{0}' section"
ERROR_FIND_VALUE = "Error while loading config : could not find '{0}' in '{1}' section"
ERROR_LOG_LEVEL = "Error while loading config : log level '{0}' not in possible values"


def readConfig(path: str) -> AppConfig:

    # Read config
    configPath = f"{path}/{CONFIG_FILE_NAME}"
    logger.debug(f"Read configuration from {configPath}")
    config = configparser.ConfigParser()
    config.read(configPath)

    # Get the ccmp backend config
    section_name = "flexisipCCMP"
    if section_name not in config:
        raise Exception(ERROR_FIND_SECTION.format(section_name))
    for value_name in [
        "enable_authentication",
        "log_path",
        "log_level",
        "sdk_log_level",
        "use_json_endpoints",
        "use_xml_endpoints",
    ]:
        if value_name not in config[section_name]:
            raise Exception(ERROR_FIND_VALUE.format(section_name, value_name))
    log_level_config = config[section_name].get("log_level")
    log_level = (
        logging.CRITICAL
        if log_level_config == "CRITICAL"
        else (
            logging.ERROR
            if log_level_config == "ERROR"
            else (
                logging.WARNING
                if log_level_config == "WARNING"
                else (
                    logging.INFO
                    if log_level_config == "INFO"
                    else logging.DEBUG if log_level_config == "DEBUG" else logging.NOTSET
                )
            )
        )
    )
    sdk_log_level_config = config[section_name].get("sdk_log_level")
    sdk_log_level = (
        logging.CRITICAL
        if sdk_log_level_config == "CRITICAL"
        else (
            logging.ERROR
            if sdk_log_level_config == "ERROR"
            else (
                logging.WARNING
                if sdk_log_level_config == "WARNING"
                else (
                    logging.INFO
                    if sdk_log_level_config == "INFO"
                    else logging.DEBUG if sdk_log_level_config == "DEBUG" else logging.NOTSET
                )
            )
        )
    )
    flexisipCCMPConfig = CCMPBackendConfig(
        enable_authentication=config[section_name].getboolean("enable_authentication"),
        log_path=config[section_name].get("log_path"),
        log_level=log_level,
        sdk_log_level=sdk_log_level,
        use_json_endpoints=config[section_name].getboolean("use_json_endpoints"),
        use_xml_endpoints=config[section_name].getboolean("use_xml_endpoints"),
    )

    # Get the conference server config
    section_name = "conferenceServer"
    if section_name not in config:
        raise Exception(ERROR_FIND_SECTION.format(section_name))
    for value_name in [
        "use_local_conference_database",
        "lime_server_url",
        "conference_focus_user",
        "conference_focus_server_domain",
        "local_database_path",
        "conference_database",
    ]:
        if value_name not in config[section_name]:
            raise Exception(ERROR_FIND_VALUE.format(section_name, value_name))
    local_database_path = config[section_name].get("local_database_path")
    conferenceServerConfig = ConferenceServerConfig(
        use_local_conference_database=config[section_name].getboolean("use_local_conference_database"),
        lime_server_url=config[section_name].get("lime_server_url"),
        conference_focus_user=config[section_name].get("conference_focus_user"),
        conference_focus_server_domain=config[section_name].get("conference_focus_server_domain"),
        local_database_path=local_database_path if local_database_path else None,
        conference_database=config[section_name].get("conference_database"),
    )

    # Get the keycloak config
    keycloakConfig: Union[KeycloakConfig, None] = None
    if flexisipCCMPConfig.enable_authentication == True:
        section_name = "keycloak"
        if section_name not in config:
            raise Exception(ERROR_FIND_SECTION.format(section_name))
        for value_name in [
            "server_url",
            "client_id",
            "realm_name",
            "update_certs_time",
            "update_certs_error_time",
            "sip_id_clim",
            "audience",
        ]:
            if value_name not in config[section_name]:
                raise Exception(ERROR_FIND_VALUE.format(section_name, value_name))
        keycloakConfig = KeycloakConfig(
            server_url=config[section_name].get("server_url"),
            client_id=config[section_name].get("client_id"),
            realm_name=config[section_name].get("realm_name"),
            update_certs_time=float(config[section_name].get("update_certs_time")),
            update_certs_error_time=float(config[section_name].get("update_certs_error_time")),
            sip_id_clim=config[section_name].get("sip_id_clim"),
            audience=config[section_name].get("audience"),
        )

    # Get the uri handler config
    uriHandlerConfig: Union[UriHandlerConfig, None] = None
    section_name = "uriHandler"
    uriHandlerConfig = None
    if section_name in config:
        if "uri_handler_url" in config[section_name]:
            uriHandlerConfig = UriHandlerConfig(uri_handler_url=config[section_name].get("uri_handler_url"),)

    appConfig = AppConfig(
        path=path,
        flexisipCCMP=flexisipCCMPConfig,
        conferenceServer=conferenceServerConfig,
        keycloak=keycloakConfig,
        uriHandler=uriHandlerConfig
    )

    logger.info(f"Loaded config: {appConfig}")

    return appConfig
