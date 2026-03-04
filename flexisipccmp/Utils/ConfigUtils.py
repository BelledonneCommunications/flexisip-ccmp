# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

from dataclasses import dataclass
import configparser
from enum import Enum
import logging
import os
from typing import Union

logger = logging.getLogger(__name__)


class AuthenticationTypeEnum(str, Enum):
    Digest = "digest"
    OpenIDConnect = "openIDConnect"


@dataclass
class CCMPBackendConfig:
    auth_type: Union[AuthenticationTypeEnum, None]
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
class OpenIDConnectConfig:
    server_url: str
    client_id: str
    realm_name: str
    update_certs_time: float
    update_certs_error_time: float
    sip_id_clim: str
    audience: str


@dataclass
class DigestConfig:
    realm_name: str
    available_algorithms: list[str]
    bdd_db: str
    bdd_host: Union[str, None]
    bdd_port: Union[int, None]
    bdd_user: str
    bdd_password: str
    bdd_password_request: str
    max_nonce_usage: Union[int, None]


@dataclass
class AppConfig:
    path: str
    flexisipCCMP: CCMPBackendConfig
    conferenceServer: ConferenceServerConfig
    open_id_connect: Union[OpenIDConnectConfig, None]
    digest: Union[DigestConfig, None]


path = os.path.dirname(os.path.abspath(__file__))

configPath = f"{path}/.."

CONFIG_FILE_NAME = "flexisipCCMP.conf"

ERROR_FIND_SECTION = "Error while loading config : could not find '{0}' section"
ERROR_FIND_VALUE = "Error while loading config : could not find '{0}' in '{1}' section"
ERROR_LOG_LEVEL = "Error while loading config : log level '{0}' not in possible values"


def readConfig(path: str) -> AppConfig:

    # Read config
    configFilePath = f"{path}/{CONFIG_FILE_NAME}"
    logger.debug(f"Read configuration from {configFilePath}")
    config = configparser.ConfigParser()
    config.read(configFilePath)

    # Get the ccmp backend config
    section_name = "flexisipCCMP"
    if section_name not in config:
        raise Exception(ERROR_FIND_SECTION.format(section_name))
    for value_name in [
        "log_path",
        "log_level",
        "sdk_log_level",
        "use_json_endpoints",
        "use_xml_endpoints",
    ]:
        if value_name not in config[section_name]:
            raise Exception(ERROR_FIND_VALUE.format(value_name, section_name))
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
                    else logging.DEBUG
                    if log_level_config == "DEBUG"
                    else logging.NOTSET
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
                    else logging.DEBUG
                    if sdk_log_level_config == "DEBUG"
                    else logging.NOTSET
                )
            )
        )
    )

    flexisipCCMPConfig = CCMPBackendConfig(
        auth_type=config[section_name].get("auth_type"),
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
            raise Exception(ERROR_FIND_VALUE.format(value_name, section_name))
    local_database_path = config[section_name].get("local_database_path")
    conferenceServerConfig = ConferenceServerConfig(
        use_local_conference_database=config[section_name].getboolean(
            "use_local_conference_database"
        ),
        lime_server_url=config[section_name].get("lime_server_url"),
        conference_focus_user=config[section_name].get("conference_focus_user"),
        conference_focus_server_domain=config[section_name].get(
            "conference_focus_server_domain"
        ),
        local_database_path=local_database_path if local_database_path else None,
        conference_database=config[section_name].get("conference_database"),
    )

    # Get the OpenID Connect config
    open_id_connect_config: Union[OpenIDConnectConfig, None] = None
    if flexisipCCMPConfig.auth_type == AuthenticationTypeEnum.OpenIDConnect:
        section_name = "openIDConnect"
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
                raise Exception(ERROR_FIND_VALUE.format(value_name, section_name))
        open_id_connect_config = OpenIDConnectConfig(
            server_url=config[section_name].get("server_url"),
            client_id=config[section_name].get("client_id"),
            realm_name=config[section_name].get("realm_name"),
            update_certs_time=float(config[section_name].get("update_certs_time")),
            update_certs_error_time=float(
                config[section_name].get("update_certs_error_time")
            ),
            sip_id_clim=config[section_name].get("sip_id_clim"),
            audience=config[section_name].get("audience"),
        )

    # Get the digest config
    digestConfig: Union[DigestConfig, None] = None
    if flexisipCCMPConfig.auth_type == AuthenticationTypeEnum.Digest:
        section_name = "digest"
        if section_name not in config:
            raise Exception(ERROR_FIND_SECTION.format(section_name))
        for value_name in [
            "realm_name",
            "available_algorithms",
            "bdd_db",
            "bdd_user",
            "bdd_password",
            "bdd_password_request",
        ]:
            if value_name not in config[section_name]:
                raise Exception(ERROR_FIND_VALUE.format(value_name, section_name))
        bdd_host = config[section_name].get("bdd_host")
        bdd_port = config[section_name].get("bdd_port")
        max_nonce_usage = config[section_name].get("max_nonce_usage")
        digestConfig = DigestConfig(
            realm_name=config[section_name].get("realm_name"),
            available_algorithms=config[section_name]
            .get("available_algorithms")
            .split(","),
            bdd_db=config[section_name].get("bdd_db"),
            bdd_password=config[section_name].get("bdd_password"),
            bdd_user=config[section_name].get("bdd_user"),
            bdd_password_request=config[section_name].get("bdd_password_request"),
            bdd_host=bdd_host if bdd_host else None,
            bdd_port=int(bdd_port) if bdd_port else None,
            max_nonce_usage=int(max_nonce_usage) if max_nonce_usage else None,
        )

    appConfig = AppConfig(
        path=path,
        flexisipCCMP=flexisipCCMPConfig,
        conferenceServer=conferenceServerConfig,
        digest=digestConfig,
        open_id_connect=open_id_connect_config,
    )

    logger.info(f"Loaded config: {appConfig}")

    return appConfig


config = readConfig(configPath)
