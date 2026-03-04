# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import secrets
import string
import re
import logging
from threading import Lock
from typing import Union
from fastapi import HTTPException
from flexisipccmp.Utils.ConfigUtils import AppConfig, config
from flexisipccmp.Conference.Conference import ConferenceListSearchFilters

logger = logging.getLogger(__name__)

XCON_VALUE_LENGTH = 64
XCON_ALLOWED_CHAR = string.ascii_letters + string.digits + "-._~"

USERNAME_REGEXP = r"[a-z0-9\+_\.\-%~]+"
CONF_SHORT_ID_REGEXP = r"[a-zA-Z0-9\.~\-_]+"
SERVER_DOMAIN_REGEXP = r"[a-z0-9\.\-]+"
GRUU_ID_REGEXP = r"[a-fA-F0-9\-]+"
USER_ID_REGEXP = rf"({USERNAME_REGEXP})@({SERVER_DOMAIN_REGEXP})"
CONF_ID_REGEXP = rf"({CONF_SHORT_ID_REGEXP})@({SERVER_DOMAIN_REGEXP})"
AUTOGENERATE_REGEXP = r"AUTO_GENERATE_[0-9]+"
AUTOGENERATE_USER_ID_REGEXP = rf"{AUTOGENERATE_REGEXP}@{SERVER_DOMAIN_REGEXP}"
AUTOGENERATE_CONF_ID_REGEXP = rf"{AUTOGENERATE_REGEXP}@({SERVER_DOMAIN_REGEXP})"
AUTOGENERATE_XCON_OBJ_ID_REGEXP = rf"xcon:{AUTOGENERATE_CONF_ID_REGEXP}"
AUTOGENERATE_XCON_USER_ID_REGEXP = rf"xcon-userid:{AUTOGENERATE_USER_ID_REGEXP}"
XCON_USER_ID_REGEXP = rf"^xcon-userid:({USER_ID_REGEXP}|{AUTOGENERATE_USER_ID_REGEXP})$"
XCON_OBJ_ID_REGEXP = rf"^xcon:({CONF_ID_REGEXP}|{AUTOGENERATE_CONF_ID_REGEXP})$"
SIP_USER_URI_REGEXP = rf"^sip:(({USERNAME_REGEXP})@({SERVER_DOMAIN_REGEXP}))(;gr=urn:uuid:{GRUU_ID_REGEXP})?$"
SIP_CONF_URI_REGEXP = rf"^sip:{USERNAME_REGEXP}@({SERVER_DOMAIN_REGEXP})(;gr={GRUU_ID_REGEXP})?;conf-id=({CONF_SHORT_ID_REGEXP})(;gr={GRUU_ID_REGEXP})?$"
XPATH_FILTER_USER_ID_REGEXP = (
    rf"info:users\/user\/@entity=['\"](xcon-userid:{USER_ID_REGEXP})['\"]"
)
XPATHFILTER_TITLE_REGEXP = (
    r"contains\(info:conference\-description\/info:subject,['\"](.*)['\"]\)"
)
XPATH_FILTER_REGEXP = rf"^\/\/conference\-info\[({XPATHFILTER_TITLE_REGEXP}|{XPATH_FILTER_USER_ID_REGEXP})( and ({XPATHFILTER_TITLE_REGEXP})| and ({XPATH_FILTER_USER_ID_REGEXP}))?\]$"


class FieldsUtils(object):
    _instance = None
    _config: AppConfig
    _lock: Lock = Lock()

    def __new__(cls, config: AppConfig):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(FieldsUtils, cls).__new__(cls)
                # Initialization
                cls._config = config
                # server_domain = config.conferenceServer.server_domain.replace(".", "\\.")
        return cls._instance

    # ------------------------------
    # ------------ Check -----------
    # ------------------------------

    def checkUserID(self, userID: str) -> bool:
        """
        Check that a userID match the corresponding regexp

        Parameters:
        - userID: the userID

        Return: true if the userID is correct, false otherwise
        """
        return re.match(f"^{USER_ID_REGEXP}$", userID) is not None

    def checkUsername(self, username: str) -> bool:
        """
        Check that a username match the corresponding regexp

        Parameters:
        - username: the username

        Return: true if the userID is correct, false otherwise
        """
        return re.match(f"^{USERNAME_REGEXP}$", username) is not None

    def checkConfID(self, confID: str) -> bool:
        """
        Check that a confID match the corresponding regexp

        Parameters:
        - confID: the confID

        Return: true if the confID is correct, false otherwise
        """
        return re.match(f"^{CONF_ID_REGEXP}$", confID) is not None

    def checkConfShortID(self, confShortID: str) -> bool:
        """
        Check that a confShortID match the corresponding regexp

        Parameters:
        - confShortID: the confShortID

        Return: true if the confShortID is correct, false otherwise
        """
        return re.match(f"^{CONF_SHORT_ID_REGEXP}$", confShortID) is not None

    def checkSIPUserURI(self, sipUserURI: str) -> bool:
        """
        Check that a SIP user URI value match the corresponding regexp

        Parameters:
        - sipUserURI: the sip user URI

        Return: true if the sipUserURI is correct, false otherwise
        """
        return re.match(SIP_USER_URI_REGEXP, sipUserURI) is not None

    def checkSIPConfURI(self, sipConfURI: str) -> bool:
        """
        Check that a SIP conf URI value match the corresponding regexp

        Parameters:
        - sipConfURI: the sip conf URI

        Return: true if the sipConfURI is correct, false otherwise
        """
        return re.match(SIP_CONF_URI_REGEXP, sipConfURI) is not None

    def checkXCONUserID(self, xconUserID: str) -> bool:
        """
        Check that a XCON user ID value match the corresponding regexp

        Parameters:
        - xconUserID: the xcon user ID

        Return: true if the xconUserID is correct, false otherwise
        """
        return re.match(XCON_USER_ID_REGEXP, xconUserID) is not None

    def checkXCONObjID(self, xconObjID: str) -> bool:
        """
        Check that a XCON obj ID value match the corresponding regexp

        Parameters:
        - xconObjID: the xcon obj ID

        Return: true if the xconObjID is correct, false otherwise
        """
        return re.match(XCON_OBJ_ID_REGEXP, xconObjID) is not None

    def isAutoGenerateValue(self, value: str) -> bool:
        """
        Check if a value is an autoGenerate one

        Parameters:
        - value: The value

        Return: true if the value is autoGenerate, false otherwise
        """
        return re.match(f"^{AUTOGENERATE_REGEXP}$", value) is not None

    def isAutoGenerateConfID(self, confID: str) -> bool:
        """
        Check if a confID is an autoGenerate one

        Parameters:
        - confID: ID of the conf

        Return: true if the confID is autoGenerate, false otherwise
        """
        return re.match(f"^{AUTOGENERATE_CONF_ID_REGEXP}$", confID) is not None

    def isAutoGenerateUserID(self, userID: str) -> bool:
        """
        Check if a userID is an autoGenerate one

        Parameters:
        - userID: ID of the conf

        Return: true if the userID is autoGenerate, false otherwise
        """
        return re.match(f"^{AUTOGENERATE_USER_ID_REGEXP}$", userID) is not None

    def isAutoGenerateXCONObjID(self, xconObjID: str) -> bool:
        """
        Check if a xconObjID is an autoGenerate one

        Parameters:
        - xconObjID: xcon ID of the object

        Return: true if the xconObjID is autoGenerate, false otherwise
        """
        return re.match(f"^{AUTOGENERATE_XCON_OBJ_ID_REGEXP}$", xconObjID) is not None

    def isAutoGenerateXCONUserID(self, xconUserID: str) -> bool:
        """
        Check if a xconUserID is an autoGenerate one

        Parameters:
        - xconUserID: xcon ID of the user

        Return: true if the xconUserID is autoGenerate, false otherwise
        """
        return re.match(f"^{AUTOGENERATE_XCON_USER_ID_REGEXP}$", xconUserID) is not None

    # ------------------------------
    # ------------ XCON ------------
    # ------------------------------

    def getUserIDFromXCONUserID(self, xconUserID: str) -> str:
        """Get the user ID from an xcon user ID (e.g. xcon-userid:toto@example.com -> toto@example.com)

        Args:
            xconUserID (str): The xconUserID value

        Returns:
            str: The userID find in the xconUserID

        Raises:
            HTTPException: If the xconUserID format is incorrect
        """
        matchingResult = re.match(XCON_USER_ID_REGEXP, xconUserID)
        if matchingResult is None:
            logger.warning(
                f"Could not extract an userID in '{xconUserID}' using the regexp '{XCON_USER_ID_REGEXP}'"
            )
            raise HTTPException(
                detail=f"Could not extract the userID from the XCON User ID value : '{xconUserID}'",
                status_code=400,
            )
        return matchingResult.group(1)

    def getUsernameFromXCONUserID(self, xconUserID: str) -> str:
        """
        Get the username from an xcon user ID (e.g. xcon-userid:toto@example.com -> toto)

        Parameters:
        - xconUserID: The xconUserID value

        Return: The username find in the xconUserID

        Raise: An HTTPException if the xconUserID format is incorrect
        """
        matchingResult = re.match(XCON_USER_ID_REGEXP, xconUserID)
        if matchingResult is None:
            logger.warning(
                f"Could not extract an username in '{xconUserID}' using the regexp '{XCON_USER_ID_REGEXP}'"
            )
            raise HTTPException(
                detail=f"Could not extract the username from the XCON User ID value : '{xconUserID}'",
                status_code=400,
            )
        return matchingResult.group(2)

    def getDomainFromXCONUserID(self, xconUserID: str) -> str:
        """
        Get the domain from an xcon user ID (e.g. xcon-userid:toto@example.com -> example.com)

        Parameters:
        - xconUserID: The xconUserID value

        Return: The domain find in the xconUserID

        Raise: An HTTPException if the xconUserID format is incorrect
        """
        matchingResult = re.match(XCON_USER_ID_REGEXP, xconUserID)
        if matchingResult is None:
            logger.warning(
                f"Could not extract the domain in '{xconUserID}' using the regexp '{XCON_USER_ID_REGEXP}'"
            )
            raise HTTPException(
                detail=f"Could not extract the domain from the XCON User ID value : '{xconUserID}'",
                status_code=400,
            )
        return matchingResult.group(3)

    def getConfIDFromXCONObjID(self, xconObjID: str) -> str:
        """
        Get the conf ID from an xcon obj ID (e.g. xcon:myID@example.com -> myID@example.com)

        Parameters:
        - xconObjID: The xconObjID value

        Return: The confID find in the xconObjID

        Raise: An HTTPException if the xconObjID format is incorrect
        """
        matchingResult = re.match(XCON_OBJ_ID_REGEXP, xconObjID)
        if matchingResult is None:
            logger.warning(
                f"Could not extract a confID in '{xconObjID}' using the regexp '{XCON_OBJ_ID_REGEXP}'"
            )
            raise HTTPException(
                detail=f"Could not extract the confID from the XCON Obj ID value : '{xconObjID}'",
                status_code=400,
            )
        return matchingResult.group(1)

    def getConfShortIDFromXCONObjID(self, xconObjID: str) -> str:
        """
        Get the conf short ID from an xcon obj ID (e.g. xcon:myID@example.com -> myID)

        Parameters:
        - xconObjID: The xconObjID value

        Return: The confShortID find in the xconObjID

        Raise: An HTTPException if the xconObjID format is incorrect
        """
        matchingResult = re.match(XCON_OBJ_ID_REGEXP, xconObjID)
        if matchingResult is None:
            logger.warning(
                f"Could not extract an confShortID in '{xconObjID}' using the regexp '{XCON_OBJ_ID_REGEXP}'"
            )
            raise HTTPException(
                detail=f"Could not extract the confShortID from the XCON Obj ID value : '{xconObjID}'",
                status_code=400,
            )
        return matchingResult.group(2)

    def createXCONUserIDFromUserID(self, userID: str) -> str:
        """
        Create the xcon user ID from an userID (e.g. toto@example.com -> xcon-userid:toto@example.com)

        Parameters:
        - userID: the user ID

        Return: The xcon user ID generated from the user ID

        Raise: An HTTPException if userID format is incorrect
        """
        if not self.checkUserID(userID):
            logger.warning(
                f"Could not create a xcon user ID from the user ID '{userID}' - user ID does not have a correct format"
            )
            raise HTTPException(
                detail=f"Could not create a xcon user ID from the user ID '{userID}' - user ID does not have a correct format",
                status_code=400,
            )
        xconUserID = f"xcon-userid:{userID}"
        return xconUserID

    def createXCONObjIDFromConfID(self, confID: str) -> str:
        """
        Create the xcon obj ID from an confID (e.g. myID@example.com -> xcon:myID@example.com)

        Parameters:
        - confID: the conf ID

        Return: The xcon obj ID generated from the conf ID

        Raise: An HTTPException if confID format is incorrect
        """
        if not self.checkConfID(confID):
            logger.warning(
                f"Could not create a xcon obj ID from the conf ID '{confID}' - conf ID does not have a correct format"
            )
            raise HTTPException(
                detail=f"Could not create a xcon obj ID from the conf ID '{confID}' - conf ID does not have a correct format",
                status_code=400,
            )
        xconObjID = f"xcon:{confID}"
        return xconObjID

    def generateXCONObjID(self, domain: Union[str, None] = None) -> str:
        """
        Generate a new XCON Obj ID

        Return : The generated XCON Obj ID
        """
        return f"xcon:{''.join(secrets.choice(XCON_ALLOWED_CHAR) for _ in range(XCON_VALUE_LENGTH))}@{domain if domain else self._config.conferenceServer.conference_focus_server_domain}"

    def createXCONUserIDFromSIPUserURI(self, sipUserID: str) -> str:
        """
        Create a XCON user ID from an SIP user URI (e.g. sip:user_id@example.com -> xcon-userid:user_id@example.com)

        Parameters:
        - sipUserID: SIP URI of the user

        Return: The XCON user ID

        Raise: An HTTPException if the sipUserID format is incorrect
        """
        if not self.checkSIPUserURI(sipUserID):
            logger.warning(
                f"Could not create a XCON user ID from the sip user URI '{sipUserID}' - SIP user URI does not have a correct format"
            )
            raise HTTPException(
                detail=f"Could not create a XCON user ID from the sip user URI '{sipUserID}' - SIP user URI does not have a correct format",
                status_code=400,
            )

        xconUserID = sipUserID.replace("sip", "xcon-userid", 1)

        return xconUserID

    # ------------------------------
    # ------------- SIP ------------
    # ------------------------------

    def getUserIDFromSIPUserURI(self, uri: str) -> str:
        """
        Get the user ID from a sip user URI (e.g. sip:myID@example.com -> myID@example.com)

        Parameters:
        - uri: The sip uri of the user

        Return: The userID find in the SIP user URI

        Raise: An HTTPException if the SIP user URI format is incorrect
        """
        matchingResult = re.match(SIP_USER_URI_REGEXP, uri)
        if matchingResult is None:
            logger.warning(
                f"Could not extract an userID in '{uri}' using the regexp '{SIP_USER_URI_REGEXP}'"
            )
            raise HTTPException(
                detail=f"Could not extract the userID from the SIP User URI : '{uri}'",
                status_code=400,
            )
        return matchingResult.group(1)

    def getUsernameFromSIPUserURI(self, uri: str) -> str:
        """
        Get the username from a sip user URI (e.g. sip:myID@example.com -> myID)

        Parameters:
        - uri: The sip uri of the user

        Return: The username find in the SIP user URI

        Raise: An HTTPException if the SIP user URI format is incorrect
        """
        matchingResult = re.match(SIP_USER_URI_REGEXP, uri)
        if matchingResult is None:
            logger.warning(
                f"Could not extract an username in '{uri}' using the regexp '{SIP_USER_URI_REGEXP}'"
            )
            raise HTTPException(
                detail=f"Could not extract the username from the SIP User URI : '{uri}'",
                status_code=400,
            )
        return matchingResult.group(2)

    def getDomainFromSIPUserURI(self, uri: str) -> str:
        """
        Get the domain from a sip user URI (e.g. sip:myID@example.com -> example.com)

        Parameters:
        - uri: The sip uri of the user

        Return: The domain find in the SIP user URI

        Raise: An HTTPException if the SIP user URI format is incorrect
        """
        matchingResult = re.match(SIP_USER_URI_REGEXP, uri)
        if matchingResult is None:
            logger.warning(
                f"Could not extract a domain in '{uri}' using the regexp '{SIP_USER_URI_REGEXP}'"
            )
            raise HTTPException(
                detail=f"Could not extract the domain from the SIP User URI : '{uri}'",
                status_code=400,
            )
        return matchingResult.group(3)

    def getConfIDFromSIPConfURI(self, uri: str) -> str:
        """
        Get the conf ID from a sip conf ID (e.g. sip:myID@example.com -> myID@example.com)

        Parameters:
        - uri: The sip uri of the conf

        Return: The confID find in the SIP conf URI

        Raise: An HTTPException if the SIP conf URI format is incorrect
        """
        matchingResult = re.match(SIP_CONF_URI_REGEXP, uri)
        if matchingResult is None:
            logger.warning(
                f"Could not extract a confID in '{uri}' using the regexp '{SIP_CONF_URI_REGEXP}'"
            )
            raise HTTPException(
                detail=f"Could not extract the confID from the SIP Conf URI : '{uri}'",
                status_code=400,
            )
        return f"{matchingResult.group(3)}@{matchingResult.group(1)}"

    def getConfShortIDFromSIPConfURI(self, uri: str) -> str:
        """
        Get the conf short ID from a sip conf ID (e.g. sip:myID@example.com -> myID)

        Parameters:
        - uri: The sip uri of the conf

        Return: The confShortID find in the SIP conf URI

        Raise: An HTTPException if the SIP conf URI format is incorrect
        """
        matchingResult = re.match(SIP_CONF_URI_REGEXP, uri)
        if matchingResult is None:
            logger.warning(
                f"Could not extract a confShortID in '{uri}' using the regexp '{SIP_CONF_URI_REGEXP}'"
            )
            raise HTTPException(
                detail=f"Could not extract the confShortID from the SIP Conf URI : '{uri}'",
                status_code=400,
            )
        return f"{matchingResult.group(3)}"

    def createSIPConfURIFromConfID(self, confID: str) -> str:
        """
        Create a SIP conf URI form a conf ID (e.g. myID@example.com -> sip:myID@example.com)

        Parameters:
        - confID: ID of the conf

        Return: The SIP conf URI

        Raise: An HTTPException if the confID format is incorrect
        """
        if not self.checkConfID(confID):
            logger.warning(
                f"Could not create a SIP conf URI from the conf ID '{confID}' - conf ID does not have a correct format"
            )
            raise HTTPException(
                detail=f"Could not create a SIP conf URI from the conf ID '{confID}' - conf ID does not have a correct format",
                status_code=400,
            )
        # TOFIX : while not able to get a conference without the gr parameter, a mapping is used. When this feature will be able, remove the confIDToGRMapping and the part ";gr=..." of the return uri
        confIDToGRMapping = {
            "jQ5NdLxId": "0ee3f37f-6df2-0071-bb9a-a4e24be30135",
        }
        gr = (
            confIDToGRMapping[confID]
            if confIDToGRMapping.get(confID)
            else "0ee3f37f-6df2-0071-bb9a-a4e24be30135"
        )
        conf_short_id = self.getConfShortIDFromConfID(confID)
        server_domain = self.getServerDomainFromConfID(confID)
        conferenceURI = f"sip:{self._config.conferenceServer.conference_focus_user}@{server_domain};conf-id={conf_short_id};gr={gr}"

        return conferenceURI

    def createSIPUserURIFromUserID(self, userID: str) -> str:
        """
        Create a SIP user URI from an user ID (e.g. user_id@example.com -> sip:user_id@example.com)

        Parameters:
        - userID: ID of the user

        Return: The SIP user URI

        Raise: An HTTPException if the userID format is incorrect
        """
        if not self.checkUserID(userID):
            logger.warning(
                f"Could not create a SIP user URI from the user ID '{userID}' - user ID does not have a correct format"
            )
            raise HTTPException(
                detail=f"Could not create a SIP user URI from the user ID '{userID}' - user ID does not have a correct format",
                status_code=400,
            )

        userURI = f"sip:{userID}"

        return userURI

    def createSIPUserURIFromXCONUserID(self, xconUserID: str) -> str:
        """
        Create a SIP user URI from an XCON user ID (e.g. xcon-userid:user_id@example.com -> sip:user_id@example.com)

        Parameters:
        - xconUserID: xcon ID of the user

        Return: The SIP user URI

        Raise: An HTTPException if the xconUserID format is incorrect
        """
        if not self.checkXCONUserID(xconUserID):
            logger.warning(
                f"Could not create a SIP user URI from the xcon user ID '{xconUserID}' - xcon user ID does not have a correct format"
            )
            raise HTTPException(
                detail=f"Could not create a SIP user URI from the xcon user ID '{xconUserID}' - xconUserID user ID does not have a correct format",
                status_code=400,
            )

        userURI = xconUserID.replace("xcon-userid", "sip", 1)

        return userURI

    # ------------------------------
    # ------------ XPATH -----------
    # ------------------------------

    def getConferenceFiltersFromXpathFilter(
        self, xpathFilter: str
    ) -> ConferenceListSearchFilters:
        """
        Get the conference filters from an xPathFilter

        Parameters:
        - xpathFilter: the value of the xpathFilter

        Return: The filters

        Raise: An HTTPException if the xPathFilter format is incorrect
        """
        searchTitle: Union[str, None] = None
        searchUserID: Union[str, None] = None
        matchingResult = re.match(XPATH_FILTER_REGEXP, xpathFilter)
        if matchingResult is None:
            logger.warning(
                f"xpathFilter {xpathFilter} does not match with the regexp {XPATH_FILTER_REGEXP}"
            )
            raise HTTPException(
                detail=f"xpathFilter {xpathFilter} does not match with the regexp {XPATH_FILTER_REGEXP}",
                status_code=400,
            )
        for group in matchingResult.groups():
            if isinstance(group, str):
                matchTitle = re.match(XPATHFILTER_TITLE_REGEXP, group)
                matchUserID = re.match(XPATH_FILTER_USER_ID_REGEXP, group)
                if matchTitle:
                    searchTitle = matchTitle.group(1)
                elif matchUserID:
                    searchUserID = matchUserID.group(1)
        return ConferenceListSearchFilters(
            searchTitle=searchTitle, searchUserId=searchUserID
        )

    # ------------------------------
    # ------------ SHORT -----------
    # ------------------------------

    def getUsernameFromUserID(self, userID: str) -> str:
        """
        Get the username from an user ID (e.g. user_id@example.com -> user_id)

        Parameters:
        - userID: ID of the user

        Return: The username

        Raise: An HTTPException if the userID format is incorrect
        """
        matchingResult = re.match(f"^{USER_ID_REGEXP}$", userID)
        if matchingResult is None:
            logger.warning(
                f"Could not extract an username in '{userID}' using the regexp '{USER_ID_REGEXP}'"
            )
            raise HTTPException(
                detail=f"Could not extract the username from the user ID value : '{userID}'",
                status_code=400,
            )
        return matchingResult.group(1)

    def getServerDomainFromUserID(self, userID: str) -> str:
        """
        Get the server domain from an user ID (e.g. user_id@example.com -> example.com)

        Parameters:
        - userID: ID of the user

        Return: The server domain

        Raise: An HTTPException if the userID format is incorrect
        """
        matchingResult = re.match(f"^{USER_ID_REGEXP}$", userID)
        if matchingResult is None:
            logger.warning(
                f"Could not extract a server domain in '{userID}' using the regexp '{USER_ID_REGEXP}'"
            )
            raise HTTPException(
                detail=f"Could not extract a server domain from the user ID value : '{userID}'",
                status_code=400,
            )
        return matchingResult.group(2)

    def getConfShortIDFromConfID(self, confID: str) -> str:
        """
        Get the conf short ID from an conf ID (e.g. myID@example.com -> myID)

        Parameters:
        - confID: ID of the conf

        Return: The conf short ID

        Raise: An HTTPException if the confID format is incorrect
        """
        matchingResult = re.match(f"^{CONF_ID_REGEXP}$", confID)
        if matchingResult is None:
            logger.warning(
                f"Could not extract a conf short ID in '{confID}' using the regexp '{CONF_ID_REGEXP}'"
            )
            raise HTTPException(
                detail=f"Could not extract a conf short ID from the conf ID value : '{confID}'",
                status_code=400,
            )
        return matchingResult.group(1)

    def getServerDomainFromConfID(self, confID: str) -> str:
        """
        Get the server domain from an conf ID (e.g. myID@example.com -> example.com)

        Parameters:
        - confID: ID of the conf

        Return: The server domain

        Raise: An HTTPException if the confID format is incorrect
        """
        matchingResult = re.match(f"^{CONF_ID_REGEXP}$", confID)
        if matchingResult is None:
            logger.warning(
                f"Could not extract a server domain in '{confID}' using the regexp '{CONF_ID_REGEXP}'"
            )
            raise HTTPException(
                detail=f"Could not extract a server domain from the conf ID value : '{confID}'",
                status_code=400,
            )
        return matchingResult.group(2)

    def getServerDomainFromAutogenerateConfID(self, confID: str) -> str:
        """
        Get the server domain from an autogenerate conf ID (e.g. AUTO_GENERATE_01@example.com -> example.com)

        Parameters:
        - confID: ID of the autogenerate conf

        Return: The server domain

        Raise: An HTTPException if the confID format is incorrect
        """
        matchingResult = re.match(f"^{AUTOGENERATE_CONF_ID_REGEXP}$", confID)
        if matchingResult is None:
            logger.warning(
                f"Could not extract a server domain in '{confID}' using the regexp '{AUTOGENERATE_CONF_ID_REGEXP}'"
            )
            raise HTTPException(
                detail=f"Could not extract a server domain from the conf ID value : '{confID}'",
                status_code=400,
            )
        return matchingResult.group(1)

    def getServerDomainFromAutogenerateXCONObjID(self, xconObjID: str) -> str:
        """
        Get the server domain from an autogenerate xcon obj ID (e.g. xcon:AUTO_GENERATE_01@example.com -> example.com)

        Parameters:
        - xconObjID: ID of the autogenerate xcon obj

        Return: The server domain

        Raise: An HTTPException if the xconObjID format is incorrect
        """
        matchingResult = re.match(f"^{AUTOGENERATE_XCON_OBJ_ID_REGEXP}$", xconObjID)
        if matchingResult is None:
            logger.warning(
                f"Could not extract a server domain in '{xconObjID}' using the regexp '{AUTOGENERATE_XCON_OBJ_ID_REGEXP}'"
            )
            raise HTTPException(
                detail=f"Could not extract a server domain from the conf ID value : '{xconObjID}'",
                status_code=400,
            )
        return matchingResult.group(1)


fieldsUtils = FieldsUtils(config)
