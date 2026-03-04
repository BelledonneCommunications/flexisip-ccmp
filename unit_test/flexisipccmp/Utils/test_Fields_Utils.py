# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import re

import pytest
from flexisipccmp.Utils.ConfigUtils import (
    AppConfig,
    AuthenticationTypeEnum,
    CCMPBackendConfig,
    ConferenceServerConfig,
)
from flexisipccmp.Utils.FieldsUtils import FieldsUtils


config: AppConfig = AppConfig(
    path="",
    flexisipCCMP=CCMPBackendConfig(
        auth_type=AuthenticationTypeEnum.OpenIDConnect,
        log_path="",
        log_level=0,
        sdk_log_level=1,
        use_json_endpoints=True,
        use_xml_endpoints=True,
    ),
    conferenceServer=ConferenceServerConfig(
        lime_server_url="",
        conference_focus_server_domain="sip.linphone.org",
        conference_focus_user="conference-focus",
        conference_database="",
        local_database_path=None,
        use_local_conference_database=True,
    ),
    digest=None,
    open_id_connect=None,
)

fieldsUtils: FieldsUtils


@pytest.fixture(scope="function", autouse=True)
def initialize_Fieldsutils(request):
    global fieldsUtils
    FieldsUtils._instance = None
    fieldsUtils = FieldsUtils(config)


# ------------------------------
# ------------ Check -----------
# ------------------------------


def test_checkUserID():
    # Case 1
    user_id = "user_id@example.com"
    assert fieldsUtils.checkUserID(user_id)

    ## Case 2
    user_id = "xcon-userid:user_id@example.com"
    assert fieldsUtils.checkUserID(user_id) is False

    ## Case 3
    user_id = "xcon:user_id@example.com"
    assert fieldsUtils.checkUserID(user_id) is False

    ## Case 4
    user_id = "user_id"
    assert fieldsUtils.checkUserID(user_id) is False

    ## Case 5
    user_id = "userID@example.com"
    assert fieldsUtils.checkUserID(user_id) is False

    ## Case 6
    user_id = "userID"
    assert fieldsUtils.checkUserID(user_id) is False

    ## Case 7
    user_id = "user_id.example.com"
    assert fieldsUtils.checkUserID(user_id) is False

    # Case 8
    user_id = "user%20id@example.com"
    assert fieldsUtils.checkUserID(user_id)


def test_checkUsername():
    # Case 1
    user_id = "user_id@example.com"
    assert fieldsUtils.checkUsername(user_id) is False

    # Case 2
    user_id = "xcon-userid:user_id@example.com"
    assert fieldsUtils.checkUsername(user_id) is False

    # Case 3
    user_id = "xcon:user_id@example.com"
    assert fieldsUtils.checkUsername(user_id) is False

    # Case 4
    user_id = "user_id"
    assert fieldsUtils.checkUsername(user_id)

    # Case 5
    user_id = "userID@example.com"
    assert fieldsUtils.checkUsername(user_id) is False

    # Case 6
    user_id = "userID"
    assert fieldsUtils.checkUsername(user_id) is False

    # Case 7
    user_id = "user_id.example.com"
    assert fieldsUtils.checkUsername(user_id)


def test_checkConfID():
    # Case 1
    conf_id = "confID@example.com"
    assert fieldsUtils.checkConfID(conf_id)

    # Case 2
    conf_id = "xcon:confID@example.com"
    assert fieldsUtils.checkConfID(conf_id) is False

    # Case 3
    conf_id = "xcon-userid:confID@example.com"
    assert fieldsUtils.checkConfID(conf_id) is False

    # Case 4
    conf_id = "confID"
    assert fieldsUtils.checkConfID(conf_id) is False

    # Case 5
    conf_id = "conf_id@example.com"
    assert fieldsUtils.checkConfID(conf_id)

    # Case 6
    conf_id = "conf_id"
    assert fieldsUtils.checkConfID(conf_id) is False

    # Case 7
    conf_id = "conf_id@example.com"
    assert fieldsUtils.checkConfID(conf_id)


def test_checkConfShortID():
    # Case 1
    conf_id = "confID@example.com"
    assert fieldsUtils.checkConfShortID(conf_id) is False

    # Case 2
    conf_id = "xcon:confID@example.com"
    assert fieldsUtils.checkConfShortID(conf_id) is False

    # Case 3
    conf_id = "xcon-userid:confID@example.com"
    assert fieldsUtils.checkConfShortID(conf_id) is False

    # Case 4
    conf_id = "confID"
    assert fieldsUtils.checkConfShortID(conf_id)

    # Case 5
    conf_id = "conf_id@example.com"
    assert fieldsUtils.checkConfShortID(conf_id) is False

    # Case 6
    conf_id = "conf_id"
    assert fieldsUtils.checkConfShortID(conf_id)

    # Case 7
    conf_id = "conf_id@example.com"
    assert fieldsUtils.checkConfShortID(conf_id) is False


def test_checkSIPUserURI():
    # Case 1
    user_id = "user_id@example.com"
    assert fieldsUtils.checkSIPUserURI(user_id) is False

    # Case 2
    user_id = "xcon-userid:user_id@example.com"
    assert fieldsUtils.checkSIPUserURI(user_id) is False

    # Case 3
    user_id = "xcon:user_id@example.com"
    assert fieldsUtils.checkSIPUserURI(user_id) is False

    # Case 4
    user_id = "sip:user_id@example.com"
    assert fieldsUtils.checkSIPUserURI(user_id)

    # Case 5
    user_id = "user_id"
    assert fieldsUtils.checkSIPUserURI(user_id) is False

    # Case 6
    user_id = "userID@example.com"
    assert fieldsUtils.checkSIPUserURI(user_id) is False

    # Case 7
    user_id = "userID"
    assert fieldsUtils.checkSIPUserURI(user_id) is False

    # Case 8
    user_id = "user_id.example.com"
    assert fieldsUtils.checkSIPUserURI(user_id) is False

    # Case 9
    user_id = "sip:user%20id@example.com"
    assert fieldsUtils.checkSIPUserURI(user_id)


def test_checkSIPConfURI():
    # Case 1
    conf_id = "confID@example.com"
    assert fieldsUtils.checkSIPConfURI(conf_id) is False

    # Case 2
    conf_id = "xcon:confID@example.com"
    assert fieldsUtils.checkSIPConfURI(conf_id) is False

    # Case 3
    conf_id = "xcon-userid:confID@example.com"
    assert fieldsUtils.checkSIPConfURI(conf_id) is False

    # Case 4
    conf_id = "sip:confID@example.com"
    assert fieldsUtils.checkSIPConfURI(conf_id) is False

    # Case 5
    conf_id = "sip:confID@example.com;conf-id=T0to"
    assert fieldsUtils.checkSIPConfURI(conf_id) is False

    # Case 6
    conf_id = "confID"
    assert fieldsUtils.checkSIPConfURI(conf_id) is False

    # Case 7
    conf_id = "conf_id@example.com"
    assert fieldsUtils.checkSIPConfURI(conf_id) is False

    # Case 8
    conf_id = "conf_id"
    assert fieldsUtils.checkSIPConfURI(conf_id) is False

    # Case 9
    conf_id = "conf_id@example.com"
    assert fieldsUtils.checkSIPConfURI(conf_id) is False

    # Case 10
    conf_id = "sip:conf_id@example.com;conf-id=T0to"
    assert fieldsUtils.checkSIPConfURI(conf_id)


def test_checkXCONUserURI():
    # Case 1
    user_id = "user_id@example.com"
    assert fieldsUtils.checkXCONUserID(user_id) is False

    # Case 2
    user_id = "xcon-userid:user_id@example.com"
    assert fieldsUtils.checkXCONUserID(user_id)

    # Case 3
    user_id = "xcon:user_id@example.com"
    assert fieldsUtils.checkXCONUserID(user_id) is False

    # Case 4
    user_id = "sip:user_id@example.com"
    assert fieldsUtils.checkXCONUserID(user_id) is False

    # Case 5
    user_id = "user_id"
    assert fieldsUtils.checkXCONUserID(user_id) is False

    # Case 6
    user_id = "userID@example.com"
    assert fieldsUtils.checkXCONUserID(user_id) is False

    # Case 7
    user_id = "userID"
    assert fieldsUtils.checkXCONUserID(user_id) is False

    # Case 8
    user_id = "user_id.example.com"
    assert fieldsUtils.checkXCONUserID(user_id) is False

    # Case 9
    user_id = "xcon-userid:user%20id@example.com"
    assert fieldsUtils.checkXCONUserID(user_id)


def test_checkXCONObjID():
    # Case 1
    conf_id = "confID@example.com"
    assert fieldsUtils.checkXCONObjID(conf_id) is False

    # Case 2
    conf_id = "xcon:confID@example.com"
    assert fieldsUtils.checkXCONObjID(conf_id)

    # Case 3
    conf_id = "xcon-userid:confID@example.com"
    assert fieldsUtils.checkXCONObjID(conf_id) is False

    # Case 4
    conf_id = "sip:confID@example.com"
    assert fieldsUtils.checkXCONObjID(conf_id) is False

    # Case 5
    conf_id = "confID"
    assert fieldsUtils.checkXCONObjID(conf_id) is False

    # Case 6
    conf_id = "conf_id@example.com"
    assert fieldsUtils.checkXCONObjID(conf_id) is False

    # Case 7
    conf_id = "conf_id"
    assert fieldsUtils.checkXCONObjID(conf_id) is False

    # Case 8
    conf_id = "conf_id@example.com"
    assert fieldsUtils.checkXCONObjID(conf_id) is False


def test_isAutoGenerateValue():
    # Case 1
    value = "AUTO_GENERATE_01"
    assert fieldsUtils.isAutoGenerateValue(value)

    # Case 2
    value = "AUTO_GENERATE_5"
    assert fieldsUtils.isAutoGenerateValue(value)

    # Case 3
    value = "AUTOGENERATE01"
    assert fieldsUtils.isAutoGenerateValue(value) is False

    # Case 4
    value = "AUTO_GENERATE_01@example.com"
    assert fieldsUtils.isAutoGenerateValue(value) is False

    # Case 5
    value = "auto_generate_01"
    assert fieldsUtils.isAutoGenerateValue(value) is False


def test_isAutoGenerateConfID():
    # Case 1
    value = "AUTO_GENERATE_01@example.com"
    assert fieldsUtils.isAutoGenerateConfID(value)

    # Case 2
    value = "AUTO_GENERATE_5@example.com"
    assert fieldsUtils.isAutoGenerateConfID(value)

    # Case 3
    value = "AUTOGENERATE01@example.com"
    assert fieldsUtils.isAutoGenerateConfID(value) is False

    # Case 4
    value = "AUTO_GENERATE_01"
    assert fieldsUtils.isAutoGenerateConfID(value) is False

    # Case 5
    value = "auto_generate_01@example.com"
    assert fieldsUtils.isAutoGenerateConfID(value) is False


def test_isAutoGenerateUserID():
    # Case 1
    value = "AUTO_GENERATE_01@example.com"
    assert fieldsUtils.isAutoGenerateUserID(value)

    # Case 2
    value = "AUTO_GENERATE_5@example.com"
    assert fieldsUtils.isAutoGenerateUserID(value)

    # Case 3
    value = "AUTOGENERATE01@example.com"
    assert fieldsUtils.isAutoGenerateUserID(value) is False

    # Case 4
    value = "AUTO_GENERATE_01"
    assert fieldsUtils.isAutoGenerateUserID(value) is False

    # Case 5
    value = "auto_generate_01@example.com"
    assert fieldsUtils.isAutoGenerateUserID(value) is False


# ------------------------------
# ------------ XCON ------------
# ------------------------------


def test_isAutoGenerateXCONObjID():
    # Case 1
    value = "xcon:AUTO_GENERATE_01@example.com"
    assert fieldsUtils.isAutoGenerateXCONObjID(value)

    # Case 2
    value = "xcon:AUTO_GENERATE_5@example.com"
    assert fieldsUtils.isAutoGenerateXCONObjID(value)

    # Case 3
    value = "xcon:AUTOGENERATE01@example.com"
    assert fieldsUtils.isAutoGenerateXCONObjID(value) is False

    # Case 4
    value = "xcon:AUTO_GENERATE_01"
    assert fieldsUtils.isAutoGenerateXCONObjID(value) is False

    # Case 5
    value = "xcon:auto_generate_01@example.com"
    assert fieldsUtils.isAutoGenerateXCONObjID(value) is False


def test_isAutoGenerateXCONUserID():
    # Case 1
    value = "xcon-userid:AUTO_GENERATE_01@example.com"
    assert fieldsUtils.isAutoGenerateXCONUserID(value)

    # Case 2
    value = "xcon-userid:AUTO_GENERATE_5@example.com"
    assert fieldsUtils.isAutoGenerateXCONUserID(value)

    # Case 3
    value = "xcon-userid:AUTOGENERATE01@example.com"
    assert fieldsUtils.isAutoGenerateXCONUserID(value) is False

    # Case 4
    value = "xcon-userid:AUTO_GENERATE_01"
    assert fieldsUtils.isAutoGenerateXCONUserID(value) is False

    # Case 5
    value = "xcon-userid:auto_generate_01@example.com"
    assert fieldsUtils.isAutoGenerateXCONUserID(value) is False


def test_getUserIDFromXCONUserID():
    xcon_user_id = "xcon-userid:user_id@example.com"
    assert fieldsUtils.getUserIDFromXCONUserID(xcon_user_id) == "user_id@example.com"


def test_getUsernameFromXCONUserID():
    xcon_user_id = "xcon-userid:user_id@example.com"
    assert fieldsUtils.getUsernameFromXCONUserID(xcon_user_id) == "user_id"

    xcon_user_id = "xcon-userid:user%20id@example.com"
    assert fieldsUtils.getUsernameFromXCONUserID(xcon_user_id) == "user%20id"


def test_getDomainFromXCONUserID():
    xcon_user_id = "xcon-userid:user_id@example.com"
    assert fieldsUtils.getDomainFromXCONUserID(xcon_user_id) == "example.com"

    xcon_user_id = "xcon-userid:user%20id@example.com"
    assert fieldsUtils.getDomainFromXCONUserID(xcon_user_id) == "example.com"


def test_getConfIDFromXCONObjID():
    xcon_obj_id = "xcon:confID@example.com"
    assert fieldsUtils.getConfIDFromXCONObjID(xcon_obj_id) == "confID@example.com"


def test_getConfShortIDFromXCONObjID():
    xcon_obj_id = "xcon:confID@example.com"
    assert fieldsUtils.getConfShortIDFromXCONObjID(xcon_obj_id) == "confID"


def test_createXCONUserIDFromUserID():
    user_id = "user_id@example.com"
    assert (
        fieldsUtils.createXCONUserIDFromUserID(user_id)
        == "xcon-userid:user_id@example.com"
    )


def test_createXCONObjIDFromConfID():
    conf_id = "confID@example.com"
    assert fieldsUtils.createXCONObjIDFromConfID(conf_id) == "xcon:confID@example.com"


# ------------------------------
# ------------- SIP ------------
# ------------------------------


def test_getUserIDFromSIPUserURI():
    # Case 1
    sip_uri = "sip:test_ccmp_01@sip.linphone.org"
    assert (
        fieldsUtils.getUserIDFromSIPUserURI(sip_uri) == "test_ccmp_01@sip.linphone.org"
    )

    # Case 2
    sip_uri = "sip:test_ccmp_02@sip.linphone.org;gr=urn:uuid:0ee3f37f-6df2-0071-bb9a-a4e24be30135"
    assert (
        fieldsUtils.getUserIDFromSIPUserURI(sip_uri) == "test_ccmp_02@sip.linphone.org"
    )


def test_getUsernameFromSIPUserURI():
    # Case 1
    sip_uri = "sip:test_ccmp_01@sip.linphone.org"
    assert fieldsUtils.getUsernameFromSIPUserURI(sip_uri) == "test_ccmp_01"

    # Case 2
    sip_uri = "sip:test_ccmp_02@sip.linphone.org;gr=urn:uuid:0ee3f37f-6df2-0071-bb9a-a4e24be30135"
    assert fieldsUtils.getUsernameFromSIPUserURI(sip_uri) == "test_ccmp_02"


def test_getDomainFromSIPUserURI():
    # Case 1
    sip_uri = "sip:test_ccmp_01@sip.linphone.org"
    assert fieldsUtils.getDomainFromSIPUserURI(sip_uri) == "sip.linphone.org"

    # Case 2
    sip_uri = "sip:test_ccmp_02@sip.linphone.org;gr=urn:uuid:0ee3f37f-6df2-0071-bb9a-a4e24be30135"
    assert fieldsUtils.getDomainFromSIPUserURI(sip_uri) == "sip.linphone.org"


def test_getConfIDFromSIPConfURI():
    sip_uri = "sip:conference-focus@sip.linphone.org;conf-id=Rfwms9ayH;gr=0ee3f37f-6df2-0071-bb9a-a4e24be30135"
    assert fieldsUtils.getConfIDFromSIPConfURI(sip_uri) == "Rfwms9ayH@sip.linphone.org"


def test_getConfShortIDFromSIPConfURI():
    sip_uri = "sip:conference-focus@sip.linphone.org;conf-id=Rfwms9ayH;gr=0ee3f37f-6df2-0071-bb9a-a4e24be30135"
    assert fieldsUtils.getConfShortIDFromSIPConfURI(sip_uri) == "Rfwms9ayH"


def test_createSIPConfURIFromConfID():
    conf_id = "myID@example.com"
    assert (
        fieldsUtils.createSIPConfURIFromConfID(conf_id)
        == "sip:conference-focus@example.com;conf-id=myID;gr=0ee3f37f-6df2-0071-bb9a-a4e24be30135"
    )


def test_createSIPUserURIFromUserID():
    user_id = "user_id@example.com"
    assert fieldsUtils.createSIPUserURIFromUserID(user_id) == "sip:user_id@example.com"


# ------------------------------
# ------------ XPATH -----------
# ------------------------------


def test_getConferenceFiltersFromXpathFilter():

    # Case 1
    xpath_filter_only_user = "//conference-info[info:users/user/@entity='xcon-userid:test_ccmp_alice@sip.linphone.org']"
    filters = fieldsUtils.getConferenceFiltersFromXpathFilter(xpath_filter_only_user)
    assert filters.searchTitle is None
    assert filters.searchUserId == "xcon-userid:test_ccmp_alice@sip.linphone.org"

    # Case 2
    xpath_filter_only_title = "//conference-info[contains(info:conference-description/info:subject,'second test')]"
    filters = fieldsUtils.getConferenceFiltersFromXpathFilter(xpath_filter_only_title)
    assert filters.searchTitle == "second test"
    assert filters.searchUserId is None

    # Case 3
    xpath_filter_both = "//conference-info[contains(info:conference-description/info:subject,'second test') and info:users/user/@entity='xcon-userid:test_ccmp_alice@sip.linphone.org']"
    filters = fieldsUtils.getConferenceFiltersFromXpathFilter(xpath_filter_both)
    assert filters.searchTitle == "second test"
    assert filters.searchUserId == "xcon-userid:test_ccmp_alice@sip.linphone.org"


# ------------------------------
# ------------ SHORT -----------
# ------------------------------


def test_getUsernameFromUserID():
    user_id = "user_id@example.com"
    assert fieldsUtils.getUsernameFromUserID(user_id) == "user_id"


def test_getServerDomainFromUserID():
    user_id = "user_id@example.com"
    assert fieldsUtils.getServerDomainFromUserID(user_id) == "example.com"


def test_getConfShortIDFromConfID():
    conf_id = "confID@example.com"
    assert fieldsUtils.getConfShortIDFromConfID(conf_id) == "confID"


def test_getServerDomainFromConfID():
    conf_id = "confID@example.com"
    assert fieldsUtils.getServerDomainFromConfID(conf_id) == "example.com"


def test_getServerDomainFromAutogenerateConfID():
    conf_id = "AUTO_GENERATE_01@example.com"
    assert fieldsUtils.getServerDomainFromAutogenerateConfID(conf_id) == "example.com"


def test_generateXCONObjID():
    for _ in range(0, 10):
        assert re.match(
            r"^xcon:[A-Za-z0-9\.\-_~]{64}@sip\.linphone\.org$",
            fieldsUtils.generateXCONObjID(),
        )

    for _ in range(0, 10):
        assert re.match(
            r"^xcon:[A-Za-z0-9\.\-_~]{64}@example\.org$",
            fieldsUtils.generateXCONObjID("example.org"),
        )


def test_createXCONUserIDFromSIPUserURI():
    sip_uri = "sip:test_ccmp_01@sip.linphone.org"
    assert (
        fieldsUtils.createXCONUserIDFromSIPUserURI(sip_uri)
        == "xcon-userid:test_ccmp_01@sip.linphone.org"
    )


def test_createSIPUserURIFromXCONUserID():
    xcon_uri = "xcon-userid:test_ccmp_01@sip.linphone.org"
    assert (
        fieldsUtils.createSIPUserURIFromXCONUserID(xcon_uri)
        == "sip:test_ccmp_01@sip.linphone.org"
    )


def test_getServerDomainFromAutogenerateXCONObjID():
    xcon_obj_id = "xcon:AUTO_GENERATE_01@example.com"
    assert (
        fieldsUtils.getServerDomainFromAutogenerateXCONObjID(xcon_obj_id)
        == "example.com"
    )
