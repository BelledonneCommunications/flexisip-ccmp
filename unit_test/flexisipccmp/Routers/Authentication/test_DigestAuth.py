# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

from unittest.mock import patch
from fastapi import HTTPException
import pytest
import asyncio
from flexisipccmp.Routers.Authentication.DigestAuth import DigestAuth
from flexisipccmp.Utils.ConfigUtils import (
    AppConfig,
    AuthenticationTypeEnum,
    CCMPBackendConfig,
    ConferenceServerConfig,
    DigestConfig,
)

VALID_DIGEST = DigestConfig(
    realm_name="example.org",
    available_algorithms=["MD5", "SHA-256"],
    bdd_db="my_db",
    bdd_host="my_host",
    bdd_port=1000,
    bdd_user="my_user",
    bdd_password="my_password",
    bdd_password_request="my_request",
    max_nonce_usage=None,
)

DIGEST_NO_ALGORITHM = DigestConfig(
    realm_name="example.org",
    available_algorithms=[],
    bdd_db="my_db",
    bdd_host="my_host",
    bdd_port=1000,
    bdd_user="my_user",
    bdd_password="my_password",
    bdd_password_request="my_request",
    max_nonce_usage=None,
)

DIGEST_BAD_ALGORITHM = DigestConfig(
    realm_name="example.org",
    available_algorithms=["MD5-SHA", "SHA-256"],
    bdd_db="my_db",
    bdd_host="my_host",
    bdd_port=1000,
    bdd_user="my_user",
    bdd_password="my_password",
    bdd_password_request="my_request",
    max_nonce_usage=None,
)

SECRET_KEY = "secret_key"
OPAQUE = "opaque"
FIXED_TIMESTAMP = 10000.00

VALID_USERNAME = "toto"
VALID_DOMAIN = "sip.example.org"
VALID_USER = f"{VALID_USERNAME}@{VALID_DOMAIN}"

USER_PASSWORD = "hashed_pass"
VALID_REALM = "example.org"
VALID_NONCE = "MTAwMDAuMCBhNTgxNjU3MzA2MWMwMWE5ZDY2MjVmYmYyMWZkZDA0NA=="  # base64(10000.0 a5816573061c01a9d6625fbf21fdd044), hash = md5(10000.0:toto@sip.example.org:secret_key)
VALID_NONCE_COUNT = "00000001"
CNONCE = "cnonce"
REQUEST_URI = "http://example.org/xml/"
REQUEST_METHOD = "POST"

VALID_NONCE_SET = {VALID_NONCE}

VALID_NONCE_COUNT_DICT = {VALID_NONCE: 0}

# HA1 = MD5(username:realm:password)
# HA2 = MD5(method:digestURI)
# For HA1: We are using USER_PASSWORD var in both algorithm
# For HA2: method: POST; digestURI: http://example.org/xml/ => HA2(MD5) = 2a1a2c5a58681e84789003ad922166c1; HA2(SHA-256)=ef0b33fd4c3fff27af52a8cbbd7abbaaca9558f0be7a6425477fb98861e5e79d
# qop = auth => response = response = MD5(HA1:nonce:nonceCount:cnonce:qop:HA2)
VALID_RESPONSE_MD5 = "e537fea64a229ce4620f8c6d3ca76ca9"  # MD5(hashed_pass:MTAwMDAuMCBhNTgxNjU3MzA2MWMwMWE5ZDY2MjVmYmYyMWZkZDA0NA==:00000001:cnonce:auth:2a1a2c5a58681e84789003ad922166c1)
VALID_RESPONSE_SHA_256 = "d64dac39b63d8cecc78c01d88d5f382d09ba0030a27801e16b8caf1a611c5bb6"  # SHA-256(hashed_pass:MTAwMDAuMCBhNTgxNjU3MzA2MWMwMWE5ZDY2MjVmYmYyMWZkZDA0NA==:00000001:cnonce:auth:ef0b33fd4c3fff27af52a8cbbd7abbaaca9558f0be7a6425477fb98861e5e79d)
# Clear password => HA1(MD5) = "f210fce9f7e0dd0b463972bfc3790d41"; HA1(SHA-256)= "52bacf905b57af8aa96f13b5fea7d8cb9bd3884b7d194e6633f0fe68873e2f5c"
VALID_RESPONSE_MD5_CLEAR_PASSWORD = "94e7a91663d13b595f22f2d2e58722c1"  # MD5(f210fce9f7e0dd0b463972bfc3790d41:MTAwMDAuMCBhNTgxNjU3MzA2MWMwMWE5ZDY2MjVmYmYyMWZkZDA0NA==:00000001:cnonce:auth:2a1a2c5a58681e84789003ad922166c1)
VALID_RESPONSE_SHA_256_CLEAR_PASSWORD = "e4e5cfc0a714fe41f8e785d85254f918af78548e539772ad2d00b835ca8bd0a5"  # SHA-256(52bacf905b57af8aa96f13b5fea7d8cb9bd3884b7d194e6633f0fe68873e2f5c:MTAwMDAuMCBhNTgxNjU3MzA2MWMwMWE5ZDY2MjVmYmYyMWZkZDA0NA==:00000001:cnonce:auth:ef0b33fd4c3fff27af52a8cbbd7abbaaca9558f0be7a6425477fb98861e5e79d)

config: AppConfig = AppConfig(
    path="",
    flexisipCCMP=CCMPBackendConfig(
        auth_type=AuthenticationTypeEnum.Digest,
        log_path="",
        log_level=0,
        sdk_log_level=1,
        use_json_endpoints=True,
        use_xml_endpoints=True,
    ),
    conferenceServer=ConferenceServerConfig(
        use_local_conference_database=True,
        lime_server_url="",
        conference_focus_user="conference-focus",
        conference_focus_server_domain="conf.example.org",
        local_database_path=None,
        conference_database="",
    ),
    digest=DigestConfig(
        realm_name="example.org",
        available_algorithms=["MD5", "SHA-256"],
        bdd_db="my_db",
        bdd_host="my_host",
        bdd_port=1000,
        bdd_user="my_user",
        bdd_password="my_password",
        bdd_password_request="my_request",
        max_nonce_usage=None,
    ),
    open_id_connect=None,
)


@pytest.mark.asyncio
async def test_DigestAuth_init():
    """
    - Step 1: No Digest Config
    - Step 2: Digest Config without algorithm
    - Step 3: Digest Config with bad algorithm
    - Step 4: Nominal Case
    """

    # Step 1
    config.digest = None
    with patch("flexisipccmp.Routers.Authentication.DigestAuth.config", config):
        with pytest.raises(EnvironmentError):
            DigestAuth()

    # Step 2
    config.digest = DIGEST_NO_ALGORITHM
    with patch("flexisipccmp.Routers.Authentication.DigestAuth.config", config):
        with pytest.raises(EnvironmentError):
            DigestAuth()

    # Step 3
    config.digest = DIGEST_BAD_ALGORITHM
    with patch("flexisipccmp.Routers.Authentication.DigestAuth.config", config):
        with pytest.raises(EnvironmentError):
            DigestAuth()

    # Step 4
    config.digest = VALID_DIGEST
    with patch("flexisipccmp.Routers.Authentication.DigestAuth.config", config):
        digest = DigestAuth()
        assert isinstance(digest.opaque, str)
        assert len(digest.opaque) > 0
        assert isinstance(digest.secret_key, str)
        assert len(digest.secret_key) > 0


@patch("flexisipccmp.Routers.Authentication.DigestAuth.config", config)
@patch("time.time")
@pytest.mark.asyncio
async def test_DigestAuth_generate_nonce(mock_time):
    """
    - Step 1: User does not have previous nonce
    - Step 2: User have previous nonce
    - Step 3: Generate multiple nonce in less than a second for the same user
    """
    mock_time.return_value = FIXED_TIMESTAMP
    digest = DigestAuth()
    digest.secret_key = SECRET_KEY

    # Step 1
    digest.nonce_set = set()
    assert digest.generate_nonce(VALID_USER) == VALID_NONCE
    assert digest.nonce_set == {VALID_NONCE}
    assert digest.nonce_count_dict.get(VALID_NONCE) == 0

    # Step 2
    digest.nonce_set = {"a_nonce"}
    digest.nonce_count_dict = {"a_nonce": 10}
    assert digest.generate_nonce(VALID_USER) == VALID_NONCE
    assert digest.nonce_set == {"a_nonce", VALID_NONCE}
    assert digest.nonce_count_dict.get(VALID_NONCE) == 0
    assert digest.nonce_count_dict.get("a_nonce") == 10

    # Step 3
    digest.nonce_set = set()
    assert digest.generate_nonce(VALID_USER) == VALID_NONCE
    mock_time.return_value = FIXED_TIMESTAMP + 0.1
    assert (
        digest.generate_nonce(VALID_USER)
        == "MTAwMDAuMSBjMzRiM2UzMDJmNjU0ZTNjYWYxZjZmYmFiNDM4NWZmNQ=="
    )
    assert digest.nonce_set == {
        VALID_NONCE,
        "MTAwMDAuMSBjMzRiM2UzMDJmNjU0ZTNjYWYxZjZmYmFiNDM4NWZmNQ==",
    }
    assert digest.nonce_count_dict.get(VALID_NONCE) == 0
    assert (
        digest.nonce_count_dict.get(
            "MTAwMDAuMSBjMzRiM2UzMDJmNjU0ZTNjYWYxZjZmYmFiNDM4NWZmNQ=="
        )
        == 0
    )


@patch("flexisipccmp.Routers.Authentication.DigestAuth.config", config)
@patch("time.time")
@pytest.mark.asyncio
async def test_DigestAuth_check_nonce(mock_time):
    """
    - Step 1: Nonce not base64
    - Step 2: Nonce does not have 2 parts
    - Step 3: Nonce has timestamp too old
    - Step 4: Nonce has timestamp in future
    - Step 5: Nonce has bad hash
    - Step 6: User does not have nonce
    - Step 7: Nonce invalid for this user
    - Step 8: Nominal case
    """
    digest = DigestAuth()
    digest.secret_key = SECRET_KEY
    digest.nonce_set = VALID_NONCE_SET.copy()

    # Step 1
    mock_time.return_value = 11000.0
    assert (
        digest.check_nonce(
            "MTAwMDAuMCBhNTgxNjU3MzA2MWMw-MWE5ZDY2MjVmYmYyMWZkZDA0NA==", VALID_USER
        )
        is False
    )

    # Step 2 Nonce = "10000.0"
    assert digest.check_nonce("MTAwMDAuMA==", VALID_USER) is False

    # Step 3
    mock_time.return_value = 50000.0
    assert digest.check_nonce(VALID_NONCE, VALID_USER) is False

    # Step 4
    mock_time.return_value = 9000.0
    assert digest.check_nonce(VALID_NONCE, VALID_USER) is False

    # Step 5 - Nonce = "10000.0 bad"
    mock_time.return_value = 11000.0
    assert digest.check_nonce("MTAwMDAuMCBiYWQ=", VALID_USER) is False

    # Step 6 - Nonce = "10000.0 b1a5b7a79b309387f0a4ede856b13f6e", md5(10000.0:emilio@sip.example.org:secret_key)
    assert (
        digest.check_nonce(
            "MTAwMDAuMCBiMWE1YjdhNzliMzA5Mzg3ZjBhNGVkZTg1NmIxM2Y2ZQ==", "emilio"
        )
        is False
    )

    # Step 7 - Nonce = "10000.0 b1a5b7a79b309387f0a4ede856b13f6e", md5(10000.0:emilio@sip.example.org:secret_key)
    assert (
        digest.check_nonce(
            "MTAwMDAuMCBiMWE1YjdhNzliMzA5Mzg3ZjBhNGVkZTg1NmIxM2Y2ZQ==", VALID_USER
        )
        is False
    )

    # Step 8
    assert digest.check_nonce(VALID_NONCE, VALID_USER) is True


@patch("flexisipccmp.Routers.Authentication.DigestAuth.config", config)
@pytest.mark.asyncio
async def test_DigestAuth_check_nonce_count():
    """
    - Step 1: nonce_count not 8 digit hexadecimal
    - Step 2: nonce does not exist
    - Step 3: nonce_count superior usage of nonce
    - Step 4: nonce_count inferior usage of nonce
    - Step 5: nonce_count exceed maximum usage (config)
    - Step 6: Nominal case
    """
    digest = DigestAuth()
    digest.nonce_count_dict = {VALID_NONCE: 10}

    # Step 1
    assert digest.check_nonce_count("00a11", VALID_NONCE) is False

    # Step 2
    assert digest.check_nonce_count("0000000b", "not_exist") is False

    # Step 3
    assert digest.check_nonce_count("0000000c", VALID_NONCE) is False

    # Step 4
    assert digest.check_nonce_count("0000000A", VALID_NONCE) is False

    # Step 5
    config.digest.max_nonce_usage = 10
    assert digest.check_nonce_count("0000000B", VALID_NONCE) is False

    # Step 6
    config.digest.max_nonce_usage = None
    assert digest.check_nonce_count("0000000B", VALID_NONCE) is True


@patch("flexisipccmp.Routers.Authentication.DigestAuth.config", config)
@patch("time.time")
@pytest.mark.asyncio
async def test_DigestAuth_get_www_authenticate(mock_time):
    """
    - Step 1: No stale
    - Step 2: Stale = false
    - Step 3: Stale = true
    """
    mock_time.return_value = FIXED_TIMESTAMP
    digest = DigestAuth()
    digest.secret_key = SECRET_KEY
    digest.opaque = OPAQUE

    # Step 1
    assert (
        digest.get_www_authenticate(VALID_USER)
        == 'Digest realm="example.org", nonce="MTAwMDAuMCBhNTgxNjU3MzA2MWMwMWE5ZDY2MjVmYmYyMWZkZDA0NA==", qop="auth", opaque="opaque", algorithm="MD5", Digest realm="example.org", nonce="MTAwMDAuMCBhNTgxNjU3MzA2MWMwMWE5ZDY2MjVmYmYyMWZkZDA0NA==", qop="auth", opaque="opaque", algorithm="SHA-256"'
    )

    # Step 2
    assert (
        digest.get_www_authenticate(VALID_USER, False)
        == 'Digest realm="example.org", nonce="MTAwMDAuMCBhNTgxNjU3MzA2MWMwMWE5ZDY2MjVmYmYyMWZkZDA0NA==", qop="auth", opaque="opaque", algorithm="MD5", Digest realm="example.org", nonce="MTAwMDAuMCBhNTgxNjU3MzA2MWMwMWE5ZDY2MjVmYmYyMWZkZDA0NA==", qop="auth", opaque="opaque", algorithm="SHA-256"'
    )

    # Step 3
    assert (
        digest.get_www_authenticate(VALID_USER, True)
        == 'Digest realm="example.org", nonce="MTAwMDAuMCBhNTgxNjU3MzA2MWMwMWE5ZDY2MjVmYmYyMWZkZDA0NA==", qop="auth", opaque="opaque", algorithm="MD5", stale=true, Digest realm="example.org", nonce="MTAwMDAuMCBhNTgxNjU3MzA2MWMwMWE5ZDY2MjVmYmYyMWZkZDA0NA==", qop="auth", opaque="opaque", algorithm="SHA-256", stale=true'
    )


@patch("flexisipccmp.Routers.Authentication.DigestAuth.config", config)
@patch("flexisipccmp.Routers.Authentication.DigestAuth.NONCE_CHECK_INTERVAL", 2)
@patch("time.time")
@pytest.mark.asyncio
async def test_DigestAuth_clear_nonces(mock_time):
    digest = DigestAuth()

    valid_nonce = VALID_NONCE  # base64(10000.0 a5816573061c01a9d6625fbf21fdd044), hash = md5(10000.0:toto@sip.example.org:secret_key)
    expried_nonce = "MjAwMC4wIGNiMDExZmMzYzI1MGNhYWRkZjRjOWYzNjlkNWRkZDIw"  # base64(2000.0 cb011fc3c250caaddf4c9f369d5ddd20), hash = md5(2000.0:pouet@sip.example.org:secret_key)
    digest.nonce_set = {valid_nonce, expried_nonce}
    digest.nonce_count_dict = {valid_nonce: 10, expried_nonce: 20}
    mock_time.return_value = 11000.0

    # Await that the nonces have been cleaned
    await asyncio.sleep(5)
    assert digest.nonce_set == {valid_nonce}
    assert digest.nonce_count_dict == {
        valid_nonce: 10,
    }


@pytest.fixture
@patch("flexisipccmp.Routers.Authentication.DigestAuth.config", config)
def digest_auth(monkeypatch):
    async def res(monkeypatch):
        monkeypatch.setattr("time.time", lambda: FIXED_TIMESTAMP)
        digest = DigestAuth()
        digest.opaque = OPAQUE
        digest.secret_key = SECRET_KEY
        digest.nonce_set = VALID_NONCE_SET.copy()
        digest.nonce_count_dict = VALID_NONCE_COUNT_DICT.copy()
        return digest

    return res(monkeypatch)


class MySQLConnectorMock:
    query_return = [(USER_PASSWORD, "MD5"), (USER_PASSWORD, "SHA-256")]

    def executeQuery(self, query, **params):
        return self.query_return


def make_credentials_str(**kwargs):
    return ",".join([f'{k}="{v}"' for k, v in kwargs.items()])


@patch("flexisipccmp.Routers.Authentication.DigestAuth.config", config)
@pytest.mark.asyncio
async def test_DigestAuth_get_auth_dependency(monkeypatch, digest_auth):
    """
    - Step 1: No credentials
    - Step 2: Missing nonce
    - Step 3: Bad nonce
    - Step 4: Missing opaque
    - Step 5: Bad opaque
    - Step 6: No username
    - Step 7: Bad username (username of conf-userid in header/body !== username in credentials)
    - Step 8: No realm
    - Step 9: Bad realm
    - Step 10: No algorithm
    - Step 11: Bad algorithm
    - Step 12: No cnonce
    - Step 13: No nonceCount
    - Step 14: Bad nonceCount
    - Step 15: No URI
    - Step 16: No qop
    - Step 17: Unsupported qop="auth-int"
    - Step 18: No response
    - Step 19: Bad response
    - Step 20: No matching user
    - Step 21: No user password matching algorithm
    - Step 22: Valid - MD5 with ha1 password
    - Step 23: Valid - SHA-256 with ha1 password
    - Step 24: Valid - MD5 with clear password
    - Step 25: Valid - SHA-256 with clear password
    - Step 26: Valid - MD5 with clear password and ha1 password
    - Step 27: Valid - SHA-256 with clear password and ha1 password
    """
    my_sql_connector_mock = MySQLConnectorMock()
    monkeypatch.setattr(
        "flexisipccmp.Routers.Authentication.DigestAuth.MySQLConnector",
        lambda **kwargs: my_sql_connector_mock,
    )

    VALID_CREDENTIALS_DATA = {
        "nonce": VALID_NONCE,
        "opaque": OPAQUE,
        "username": VALID_USERNAME,
        "algorithm": "MD5",
        "response": VALID_RESPONSE_MD5,
        "realm": VALID_REALM,
        "uri": REQUEST_URI,
        "cnonce": CNONCE,
        "nc": VALID_NONCE_COUNT,
        "qop": "auth",
    }

    digest_auth = await digest_auth
    # Step 1
    with pytest.raises(HTTPException):
        await digest_auth.get_auth_dependency()(
            None, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
        )

    # Step 2
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    credentials_data.pop("nonce")
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    with pytest.raises(HTTPException):
        await digest_auth.get_auth_dependency()(
            mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
        )

    # Step 3
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    credentials_data.update({"nonce": "bad_nonce"})
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    with pytest.raises(HTTPException):
        await digest_auth.get_auth_dependency()(
            mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
        )

    # Step 4
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    credentials_data.pop("opaque")
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    with pytest.raises(HTTPException):
        await digest_auth.get_auth_dependency()(
            mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
        )

    # Step 5
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    credentials_data.update({"opaque": "bad_opaque"})
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    with pytest.raises(HTTPException):
        await digest_auth.get_auth_dependency()(
            mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
        )

    # Step 6
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    credentials_data.pop("username")
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    with pytest.raises(HTTPException):
        await digest_auth.get_auth_dependency()(
            mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
        )

    # Step 7
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    with pytest.raises(HTTPException):
        await digest_auth.get_auth_dependency()(
            mock_credentials, "emilio", VALID_DOMAIN, REQUEST_METHOD
        )

    # Step 8
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    credentials_data.pop("realm")
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    with pytest.raises(HTTPException):
        await digest_auth.get_auth_dependency()(
            mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
        )

    # Step 9
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    credentials_data.update({"realm": "bad.com"})
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    with pytest.raises(HTTPException):
        await digest_auth.get_auth_dependency()(
            mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
        )

    # Step 10
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    credentials_data.pop("algorithm")
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    with pytest.raises(HTTPException):
        await digest_auth.get_auth_dependency()(
            mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
        )

    # Step 11
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    credentials_data.update({"algorithm": "MD5-sess"})
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    with pytest.raises(HTTPException):
        await digest_auth.get_auth_dependency()(
            mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
        )

    # Step 12
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    credentials_data.pop("cnonce")
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    with pytest.raises(HTTPException):
        await digest_auth.get_auth_dependency()(
            mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
        )

    # Step 13
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    credentials_data.pop("nc")
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    with pytest.raises(HTTPException):
        await digest_auth.get_auth_dependency()(
            mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
        )

    # Step 14
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    credentials_data.update({"nc": "00000002"})
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    with pytest.raises(HTTPException):
        await digest_auth.get_auth_dependency()(
            mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
        )

    # Step 15
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    credentials_data.pop("uri")
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    with pytest.raises(HTTPException):
        await digest_auth.get_auth_dependency()(
            mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
        )

    # Step 16
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    credentials_data.pop("qop")
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    with pytest.raises(HTTPException):
        await digest_auth.get_auth_dependency()(
            mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
        )

    # Step 17
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    credentials_data.update({"qop": "auth-int"})
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    with pytest.raises(HTTPException):
        await digest_auth.get_auth_dependency()(
            mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
        )

    # Step 18
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    credentials_data.pop("response")
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    with pytest.raises(HTTPException):
        await digest_auth.get_auth_dependency()(
            mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
        )

    # Step 19
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    credentials_data.update({"response": "bad_response"})
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    with pytest.raises(HTTPException):
        await digest_auth.get_auth_dependency()(
            mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
        )

    # Step 20
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    my_sql_connector_mock.query_return = []
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    with pytest.raises(HTTPException):
        await digest_auth.get_auth_dependency()(
            mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
        )
    my_sql_connector_mock.query_return = [
        (USER_PASSWORD, "MD5"),
        (USER_PASSWORD, "SHA-256"),
    ]

    # Step 21
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    credentials_data.update({"algorithm": "SHA-256"})
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    with pytest.raises(HTTPException):
        await digest_auth.get_auth_dependency()(
            mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
        )

    # Step 22
    digest_auth.nonce_count_dict = VALID_NONCE_COUNT_DICT.copy()
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    assert await digest_auth.get_auth_dependency()(
        mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
    ) == (VALID_USERNAME, VALID_DOMAIN)
    assert digest_auth.nonce_count_dict.get(VALID_NONCE) == 1

    # Step 23
    digest_auth.nonce_count_dict = VALID_NONCE_COUNT_DICT.copy()
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    credentials_data.update({"algorithm": "SHA-256"})
    credentials_data.update({"response": VALID_RESPONSE_SHA_256})
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    assert await digest_auth.get_auth_dependency()(
        mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
    ) == (VALID_USERNAME, VALID_DOMAIN)
    assert digest_auth.nonce_count_dict.get(VALID_NONCE) == 1

    # Step 24
    digest_auth.nonce_count_dict = VALID_NONCE_COUNT_DICT.copy()
    my_sql_connector_mock.query_return = [(USER_PASSWORD, "CLRTXT")]
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    credentials_data.update({"response": VALID_RESPONSE_MD5_CLEAR_PASSWORD})
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    assert await digest_auth.get_auth_dependency()(
        mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
    ) == (VALID_USERNAME, VALID_DOMAIN)
    assert digest_auth.nonce_count_dict.get(VALID_NONCE) == 1

    # Step 25
    digest_auth.nonce_count_dict = VALID_NONCE_COUNT_DICT.copy()
    my_sql_connector_mock.query_return = [(USER_PASSWORD, "CLRTXT")]
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    credentials_data.update({"algorithm": "SHA-256"})
    credentials_data.update({"response": VALID_RESPONSE_SHA_256_CLEAR_PASSWORD})
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    assert await digest_auth.get_auth_dependency()(
        mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
    ) == (VALID_USERNAME, VALID_DOMAIN)
    assert digest_auth.nonce_count_dict.get(VALID_NONCE) == 1

    # Step 26
    digest_auth.nonce_count_dict = VALID_NONCE_COUNT_DICT.copy()
    my_sql_connector_mock.query_return = [
        (USER_PASSWORD, "CLRTXT"),
        (USER_PASSWORD, "MD5"),
        (USER_PASSWORD, "SHA-256"),
    ]
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    assert await digest_auth.get_auth_dependency()(
        mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
    ) == (VALID_USERNAME, VALID_DOMAIN)
    assert digest_auth.nonce_count_dict.get(VALID_NONCE) == 1

    # Step 27
    digest_auth.nonce_count_dict = VALID_NONCE_COUNT_DICT.copy()
    credentials_data = VALID_CREDENTIALS_DATA.copy()
    credentials_data.update({"algorithm": "SHA-256"})
    credentials_data.update({"response": VALID_RESPONSE_SHA_256})
    mock_credentials = type(
        "Creds", (), {"credentials": make_credentials_str(**credentials_data)}
    )()
    assert await digest_auth.get_auth_dependency()(
        mock_credentials, REQUEST_URI, REQUEST_METHOD, VALID_USERNAME, VALID_DOMAIN
    ) == (VALID_USERNAME, VALID_DOMAIN)
    assert digest_auth.nonce_count_dict.get(VALID_NONCE) == 1
