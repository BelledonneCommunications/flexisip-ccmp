# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

from unittest.mock import patch
import pytest
import requests_mock
from flexisipccmp.Routers.Authentication.OpenIDConnectAuth import OpenIDConnectAuth
from flexisipccmp.Utils.ConfigUtils import (
    AppConfig,
    AuthenticationTypeEnum,
    CCMPBackendConfig,
    ConferenceServerConfig,
    OpenIDConnectConfig,
)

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
        use_local_conference_database=True,
        lime_server_url="",
        conference_focus_user="conference-focus",
        conference_focus_server_domain="conf.example.org",
        local_database_path=None,
        conference_database="",
    ),
    digest=None,
    open_id_connect=OpenIDConnectConfig(
        server_url="https://keycloak.linphone.org:8443/",
        client_id="linphone",
        realm_name="belledonne-communications",
        update_certs_time=10,
        update_certs_error_time=0.5,
        sip_id_clim="sip_identity",
        audience="account",
    ),
)


# Valid until Wed Oct 14 2043 15:58:37 GMT+0200
A_KEY = "MIIDXTCCAkWgAwIBAgIUb6w35A7mmnxYyBTstTV5VMOwq6swDQYJKoZIhvcNAQELBQAwPjELMAkGA1UEBhMCRlIxEzARBgNVBAgMClNvbWUtU3RhdGUxCzAJBgNVBAoMAkJDMQ0wCwYDVQQDDARURVNUMB4XDTI0MDgxNDEzNTgzN1oXDTQzMTAxNDEzNTgzN1owPjELMAkGA1UEBhMCRlIxEzARBgNVBAgMClNvbWUtU3RhdGUxCzAJBgNVBAoMAkJDMQ0wCwYDVQQDDARURVNUMIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEApxYlOacaRuYgTvU18k+QKlfmp/n+Qcjet3F0WI5SU/X6aQtl9YWusnx3ZzDwvhfnF50KLE58FtHLsRQstBD8M8NtKUK33qwWlV+TwQ5RZkVbbAkrpJN57YYgKER8XINFtqsn6Z+FlIOmBtjvEIW+s+1KuPqCqyy6Dx7llzCMSWKx8dRYU8vp/FYEIqjn3aG7dz/MhlJXkIMnzF4ZADzNUtbmOJt5UOMjpA/rRvuj2qBGNwPPe1q2IX7As7ECJq54X4J+l0XEn2KuuYE4Rp2iRHtgUEinVQzE/Lmu7rGWau0Y0dFZJQHKb8/Yc1f90fdFEAgGfe/dfVTSfVWYm9cEOQIDAQABo1MwUTAdBgNVHQ4EFgQUuayZQrYHMBQUhJ3iFrTMoW5ZzoowHwYDVR0jBBgwFoAUuayZQrYHMBQUhJ3iFrTMoW5ZzoowDwYDVR0TAQH/BAUwAwEB/zANBgkqhkiG9w0BAQsFAAOCAQEAaQ+nTObUPO9sEDfDhGD+3slWMxdGzrAkplVbdbEV/FHzk6ITZ1+V6X2J+IZmY/Ostn3vvlJ3HhWedQqRWistNC60mvVbiRgRpJK4uh3e9oOAtrVSSJweQ7roEoPIsXdxjCHN/foKt6/TBwsSQ/w3qaMCgREOQgA+8O1cpQJNeTe0EnpshQIzEvyBDZXDDQ4xUhj2kDlJGlhYz4sCdbcnnC/nLQwnkDO8F8I+JZwY64tvuGMfAU7xJvMR5D/njHw5UmOUkcbdqzUm3d8VFE2y6iFsfVCT3wYQXUlf4PPcJOYU2JctsqIA/zZDQUlDsjsoHOI/rXrv5m54seJO3jN2Fg=="

# Valid until Mon Sep 05 2039 16:07:06 GMT+0200
B_KEY = "MIIDnzCCAoegAwIBAgIUScbjBLdHJtZ/7GwaEWxMETZn4UkwDQYJKoZIhvcNAQELBQAwXzELMAkGA1UEBhMCRlIxDzANBgNVBAgMBkZyYW5jZTEMMAoGA1UEBwwDLi4uMSEwHwYDVQQKDBhJbnRlcm5ldCBXaWRnaXRzIFB0eSBMdGQxDjAMBgNVBAMMBVRFU1QzMB4XDTI0MDgxNDE0MDcwNloXDTM5MDkwNTE0MDcwNlowXzELMAkGA1UEBhMCRlIxDzANBgNVBAgMBkZyYW5jZTEMMAoGA1UEBwwDLi4uMSEwHwYDVQQKDBhJbnRlcm5ldCBXaWRnaXRzIFB0eSBMdGQxDjAMBgNVBAMMBVRFU1QzMIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAuBiSNHxc3SxhnDsbQ4vcYBkjOftL4ujoaHtw5PdCBn8ZY1JqwtP10iiV5Q20T02DX9Dz7Sv9tqofeBgY+sXXNAEo8/a5zq/G52+HtCvyVpVU1MPubXEHq6r7Ti/M3SLyoZK/ZulgY880FiTVcU2AbEhmDwCshZ9q9z4dOb3xUw77kghx+zRNH3RlZq4VU8D2WhDWO31fHhr6f3/W/Jadwocl2IW1ZqyfJG5kKgc9H5pVxsIaFWF25T7C6WPhHpLd6B84rdISPmbF/5viWR3Be26HGDBBkwfTQfyW+h9e/mhSwwYNgwdxEU9LZP71Du19Ujg8oPb1WXq9n0aXF8cleQIDAQABo1MwUTAdBgNVHQ4EFgQUNJnSK+SzkJSMs5Kbc3IF3Gnj5vEwHwYDVR0jBBgwFoAUNJnSK+SzkJSMs5Kbc3IF3Gnj5vEwDwYDVR0TAQH/BAUwAwEB/zANBgkqhkiG9w0BAQsFAAOCAQEAAJ2qJheJ93JLbJSko9ofzeGL/kXRzzn8CVR7jx/Dg103iL6wLWHloqChtWNvi1OoHQIcvMxO9UV5vGXPbxil/Ok8mCWcHDZJN8SHdhZHhEfXTp4LK6KqXvtkKlCH/I/MTYMDJD2dp6h7tMEph2LO0lPdaSraGkasvN1TnBtylujtzivqvVcuUpMnbawhMqAbPAx0hZq4nHa/lYEHivM6YQXesc1C/7EDkqvea21n1T0/o9NivUVYlR0CCAAV40pDuU+QTYZL6P0wvXZIe81rcOe83I+XUqi5u492kdsGA6QNIut70VT8q39wODV6jfwFnmld8b/bY4krW5u/IAr3mg=="

# Valid until Mon Aug 21 2034 15:55:27 GMT+0200
C_KEY = "MIIDiTCCAnGgAwIBAgIUS5ND3xGprsS0VfI+GvDcZvn0eIowDQYJKoZIhvcNAQELBQAwVDELMAkGA1UEBhMCQVUxEzARBgNVBAgMClNvbWUtU3RhdGUxITAfBgNVBAoMGEludGVybmV0IFdpZGdpdHMgUHR5IEx0ZDENMAsGA1UEAwwEVEVTVDAeFw0yNDA4MTQxMzU1MjdaFw0zNDA4MjExMzU1MjdaMFQxCzAJBgNVBAYTAkFVMRMwEQYDVQQIDApTb21lLVN0YXRlMSEwHwYDVQQKDBhJbnRlcm5ldCBXaWRnaXRzIFB0eSBMdGQxDTALBgNVBAMMBFRFU1QwggEiMA0GCSqGSIb3DQEBAQUAA4IBDwAwggEKAoIBAQDNPba3NySInu4OIHaKKaTBegcxTbG6/NBr5jpjyTkOT+rUb26baghDcyFcaW5D4Wzl/WGl0l4CiOzoLsjhYsiKQwfZ97ixWEZPUePEyrHkxQq6Qe64hyr5kq0X2JWgnymAoocrcdvVj37X0eJbYjiogpbHPffcmZQUjJbrIxt1XXW9e/hoDEFy9oOY7qmb8TU4bUMKgxdM/z8JhE6Kiz5YA0DeWVkDRviixPYHgf9hRigrFbv2GtAFqRa5sTXn+h0RKNUd3Y6Lwjbl3ZaFhHLGOXdRmnHZbj8/1OiFxqK9Nx56edpTrLNALglLEIXA1nCbdDS+T5LOxMB/ljZy1ta7AgMBAAGjUzBRMB0GA1UdDgQWBBQc0E1+AFY4DC8OwE2VLDWcXaK4xjAfBgNVHSMEGDAWgBQc0E1+AFY4DC8OwE2VLDWcXaK4xjAPBgNVHRMBAf8EBTADAQH/MA0GCSqGSIb3DQEBCwUAA4IBAQCjXLp7G54ZiV87sGvZVxTaCiHUrVEiyg7o2yigPdUvwlz5O6+JGW4bVGwr+36F0cLsisqd3leBejWaVCAlLlgBYiQEZ6NQ2x1d/mx/3Kiim2d4RVKX64qKFdww9BkKRjnQvbqOD/SgyRlWWEoU2nnB9BLYVLdxjgwuOI+lDmnGEFSWUbNSaMHhjb2TwaH8IBYX7h6MqRxmr5hT0yNvBo9HV6GHS/pAI4AbjdA9dvYLVBdLcsSd4lljZ4RO9lIdeEQTTOoVMYQlPlyIioZhgUNwdJEx0wcaEmcSjIpsK8Y1siePHxug/0IT52tDw8n1CjGC5Px9vLyUGcUn3gYdYQxE"

# Valid until Thu Aug 15 2024 15:41:34 GMT+0200
E_KEY = "MIIDiTCCAnGgAwIBAgIULKeCa1H06sP2PgE+GUbL/ftBdIcwDQYJKoZIhvcNAQELBQAwVDELMAkGA1UEBhMCQVUxEzARBgNVBAgMClNvbWUtU3RhdGUxITAfBgNVBAoMGEludGVybmV0IFdpZGdpdHMgUHR5IEx0ZDENMAsGA1UEAwwEVEVTVDAeFw0yNDA4MTQxMzQxMzRaFw0yNDA4MTUxMzQxMzRaMFQxCzAJBgNVBAYTAkFVMRMwEQYDVQQIDApTb21lLVN0YXRlMSEwHwYDVQQKDBhJbnRlcm5ldCBXaWRnaXRzIFB0eSBMdGQxDTALBgNVBAMMBFRFU1QwggEiMA0GCSqGSIb3DQEBAQUAA4IBDwAwggEKAoIBAQCj7k7y3xCVD+ypWQjM+frdTA9t2w5huhVBvfLazN8Tosg2j6nZf8gsmloGZSInYxfmk7sbVhq2nr7yjG8PABh84rpjXFKJ0doBXoR3tWNBjAD76TLwZlT5jZW4IcZSI5PfPc+S0hd0miAWzNkFvFn2JHLBFFiKJAjzwZpRvW/Dx5I0JHXbHURfzFPhF9WjLnKPJACgX3vs3LGCmpqATkvRLrqgQrbRx0HVsjGAESbGsQhZrS+2ZbTzD3WUyDBk7ZmtiYC0Rf3W3QqogaolluRI8xNM3/mp13g4/kxUy/uSsfbExZ3WuYUYyZwzG3bg9zHf4YE6Ey1oya1BJ8GTih3RAgMBAAGjUzBRMB0GA1UdDgQWBBT/maAWzVvOhQGbhHHBGGjo4Y7/pzAfBgNVHSMEGDAWgBT/maAWzVvOhQGbhHHBGGjo4Y7/pzAPBgNVHRMBAf8EBTADAQH/MA0GCSqGSIb3DQEBCwUAA4IBAQCXgGEovNHRq2i7+8OZtZ5FGgWf8728l35TxO0Xy4ykEmWIxN0wbNFFoHSaf7L3rXHwIxd9GWPPeLOoH+XakkuK9QctLrrs4awAcMlm7y223eebA9rgacLc+370ox6uM6ByzW/JTe6S3WfUj2bHonNHpP5nHDdTjR5j6SP2XEwu5Aby2jOZ3OqzLBq/5/H9xpmqV87ilo/og+Z1riEqDO7xKYNhqx443e6PfSlfgKvKl/waxb7VTqgJHbay3wTxNG+9k+Jwa7OF1VOUaqeLBUywSVphWSn1kkFQddKVj/xBnUlzCO0y6FZLOTH00sfQyBFyM7hArXeITz7RzeUsRef/"


@patch("flexisipccmp.Routers.Authentication.OpenIDConnectAuth.config", config)
def test_OpenIDConnectAuth_new():
    """
    - Step 1: well_known empty
    - Step 2: well_known not a dict
    - Step 3: well_known no token_endpoint
    - Step 4: token_endpoint not string
    - Step 5: well_known no issuer
    - Step 6: issuer not string
    - Step 7: jwks_uri no issuer
    - Step 8: jwks_uri not string
    - Step 9: Nominal case
    """
    # Step 1
    well_known = ""
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            json=well_known,
        )
        with pytest.raises(Exception):
            OpenIDConnectAuth()

    # Step 2
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            text="toto",
        )
        with pytest.raises(Exception):
            OpenIDConnectAuth()

    # Step 3
    well_known = {"issuer": "http://issuer.mock", "jwks_uri": "http://jkws_uris.mock"}
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            json=well_known,
        )
        with pytest.raises(Exception):
            OpenIDConnectAuth()

    # Step 4
    well_known = {
        "token_endpoint": ["http://token.mock"],
        "issuer": "http://issuer.mock",
        "jwks_uri": "http://jkws_uris.mock",
    }
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            json=well_known,
        )
        with pytest.raises(Exception):
            OpenIDConnectAuth()

    # Step 5
    well_known = {
        "token_endpoint": "http://token.mock",
        "jwks_uri": "http://jkws_uris.mock",
    }
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            json=well_known,
        )
        with pytest.raises(Exception):
            OpenIDConnectAuth()

    # Step 6
    well_known = {
        "token_endpoint": "http://token.mock",
        "issuer": {"url": "http://issuer.mock"},
        "jwks_uri": "http://jkws_uris.mock",
    }
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            json=well_known,
        )
        with pytest.raises(Exception):
            OpenIDConnectAuth()

    # Step 7
    well_known = {"token_endpoint": "http://token.mock", "issuer": "http://issuer.mock"}
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            json=well_known,
        )
        with pytest.raises(Exception):
            OpenIDConnectAuth()

    # Step 8
    well_known = {
        "token_endpoint": "http://token.mock",
        "issuer": "http://issuer.mock",
        "jwks_uri": {"url": "http://issuer.mock"},
    }
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            json=well_known,
        )
        with pytest.raises(Exception):
            OpenIDConnectAuth()

    # Step 9
    well_known = {
        "token_endpoint": "http://token.mock",
        "issuer": "http://issuer.mock",
        "jwks_uri": "http://jkws_uris.mock",
    }
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            json=well_known,
        )
        open_id_connect_auth = OpenIDConnectAuth()
        assert open_id_connect_auth.tokenURL == "http://token.mock"
        assert open_id_connect_auth.issuerURL == "http://issuer.mock"


@patch("flexisipccmp.Routers.Authentication.OpenIDConnectAuth.config", config)
def test_OpenIDConnectAuth_updateCerts():
    """
    - Step 01: Certs not a dictionary
    - Step 02: Certs empty
    - Step 03: Certs keys not exist
    - Step 04: Certs keys not a list
    - Step 05: Certs key not a dict
    - Step 06: Certs key does not have a kid
    - Step 07: Certs kid is not correct
    - Step 08: Certs key does not have a x5c
    - Step 09: Certs x5c is not correct
    - Step 10: Certs key does not have a use
    - Step 11: Certs use is not correct
    - Step 12: Certs x5c is not decodable
    - Step 13: Certs x5c is not valid (too old)
    - Step 14: Nominal case
    """

    well_known = {
        "token_endpoint": "http://token.mock",
        "issuer": "http://issuer.mock",
        "jwks_uri": "http://jkws_uris.mock",
    }

    # Step 1
    certs = "toto"
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            json=well_known,
        )
        m.get(
            "http://jkws_uris.mock/",
            text=certs,
        )
        open_id_connect_auth = OpenIDConnectAuth()
        with pytest.raises(Exception):
            open_id_connect_auth.updateCerts()

    # Step 2
    certs = {}
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            json=well_known,
        )
        m.get(
            "http://jkws_uris.mock/",
            json=certs,
        )
        open_id_connect_auth = OpenIDConnectAuth()
        with pytest.raises(Exception):
            open_id_connect_auth.updateCerts()

    # Step 3
    certs = {"toto": "tata"}
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            json=well_known,
        )
        m.get(
            "http://jkws_uris.mock/",
            json=certs,
        )
        open_id_connect_auth = OpenIDConnectAuth()
        with pytest.raises(Exception):
            open_id_connect_auth.updateCerts()

    # Step 4
    certs = {"keys": {"tata": "tutu"}}
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            json=well_known,
        )
        m.get(
            "http://jkws_uris.mock/",
            json=certs,
        )
        open_id_connect_auth = OpenIDConnectAuth()
        with pytest.raises(Exception):
            open_id_connect_auth.updateCerts()

    # Step 5
    certs = {"keys": ["test"]}
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            json=well_known,
        )
        m.get(
            "http://jkws_uris.mock/",
            json=certs,
        )
        open_id_connect_auth = OpenIDConnectAuth()
        open_id_connect_auth.updateCerts()
        assert open_id_connect_auth.certs == {}

    # Step 6
    certs = {"keys": [{"toto": "tata", "x5c": [A_KEY], "use": "sig"}]}
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            json=well_known,
        )
        m.get(
            "http://jkws_uris.mock/",
            json=certs,
        )
        open_id_connect_auth = OpenIDConnectAuth()
        open_id_connect_auth.updateCerts()
        assert open_id_connect_auth.certs == {}

    # Step 7
    certs = {"keys": [{"kid": ["aKID"], "x5c": [A_KEY], "use": "sig"}]}
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            json=well_known,
        )
        m.get(
            "http://jkws_uris.mock/",
            json=certs,
        )
        open_id_connect_auth = OpenIDConnectAuth()
        open_id_connect_auth.updateCerts()
        assert open_id_connect_auth.certs == {}

    # Step 8
    certs = {"keys": [{"kid": "aKID", "use": "sig"}]}
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            json=well_known,
        )
        m.get(
            "http://jkws_uris.mock/",
            json=certs,
        )
        open_id_connect_auth = OpenIDConnectAuth()
        open_id_connect_auth.updateCerts()
        assert open_id_connect_auth.certs == {}

    # Step 9
    certs = {"keys": [{"kid": "aKID", "x5c": A_KEY, "use": "sig"}]}
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            json=well_known,
        )
        m.get(
            "http://jkws_uris.mock/",
            json=certs,
        )
        open_id_connect_auth = OpenIDConnectAuth()
        open_id_connect_auth.updateCerts()
        assert open_id_connect_auth.certs == {}

    # Step 10
    certs = {"keys": [{"kid": "aKID", "x5c": [A_KEY]}]}
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            json=well_known,
        )
        m.get(
            "http://jkws_uris.mock/",
            json=certs,
        )
        open_id_connect_auth = OpenIDConnectAuth()
        open_id_connect_auth.updateCerts()
        assert open_id_connect_auth.certs == {}

    # Step 11
    certs = {"keys": [{"kid": "aKID", "x5c": [A_KEY], "use": "exp"}]}
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            json=well_known,
        )
        m.get(
            "http://jkws_uris.mock/",
            json=certs,
        )
        open_id_connect_auth = OpenIDConnectAuth()
        open_id_connect_auth.updateCerts()
        assert open_id_connect_auth.certs == {}

    # Step 12
    certs = {"keys": [{"kid": "aKID", "x5c": ["a_key"], "use": "sig"}]}
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            json=well_known,
        )
        m.get(
            "http://jkws_uris.mock/",
            json=certs,
        )
        open_id_connect_auth = OpenIDConnectAuth()
        open_id_connect_auth.updateCerts()
        assert open_id_connect_auth.certs == {}

    # Step 13
    certs = {"keys": [{"kid": "eKID", "x5c": [E_KEY], "use": "sig"}]}
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            json=well_known,
        )
        m.get(
            "http://jkws_uris.mock/",
            json=certs,
        )
        open_id_connect_auth = OpenIDConnectAuth()
        open_id_connect_auth.updateCerts()
        assert open_id_connect_auth.certs == {}

    # Step 14
    certs = {
        "keys": [
            {"kid": "aKID", "x5c": [A_KEY], "use": "sig"},
            {"kid": "bKID", "x5c": ["bKey"], "use": "exp"},
            {"kid": "cKID", "x5c": [C_KEY], "use": "sig"},
            {"kid": "dKID", "use": "sig"},
            {"kid": "eKID", "x5c": [E_KEY], "use": "sig"},
        ]
    }
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/.well-known/openid-configuration",
            json=well_known,
        )
        m.get(
            "http://jkws_uris.mock/",
            json=certs,
        )
        open_id_connect_auth = OpenIDConnectAuth()
        open_id_connect_auth.updateCerts()
        assert open_id_connect_auth.certs == {
            "aKID": A_KEY,
            "cKID": C_KEY,
        }


@pytest.mark.asyncio
@patch("flexisipccmp.Routers.Authentication.OpenIDConnectAuth.config", config)
async def test_OpenIDConnectAuth_getCertForKID():
    """
    - Step 1: Certs exist
    - Step 2: Certs not exist but exist when reload certs
    - Step 3: Certs not exist and not exist when reload certs
    """

    # Step 1
    open_id_connect_auth = OpenIDConnectAuth()
    open_id_connect_auth.certs = {
        "aKID": A_KEY,
        "cKID": C_KEY,
    }
    certs = {
        "keys": [
            {"kid": "bKID", "x5c": [B_KEY], "use": "sig"},
            {"kid": "cKID", "x5c": [C_KEY], "use": "sig"},
        ]
    }
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/protocol/openid-connect/certs",
            json=certs,
        )
        assert (
            await open_id_connect_auth.getCertForKID("cKID")
            == "-----BEGIN CERTIFICATE-----\n"
            f"{C_KEY}"
            "\n-----END CERTIFICATE-----"
        )
        assert open_id_connect_auth.certs == {
            "aKID": A_KEY,
            "cKID": C_KEY,
        }

    # Step 2
    open_id_connect_auth = OpenIDConnectAuth()
    open_id_connect_auth.start()
    open_id_connect_auth.certs = {
        "aKID": A_KEY,
        "cKID": C_KEY,
    }
    certs = {
        "keys": [
            {"kid": "bKID", "x5c": [B_KEY], "use": "sig"},
            {"kid": "cKID", "x5c": [C_KEY], "use": "sig"},
        ]
    }
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/protocol/openid-connect/certs",
            json=certs,
        )
        assert (
            await open_id_connect_auth.getCertForKID("bKID")
            == "-----BEGIN CERTIFICATE-----\n"
            f"{B_KEY}"
            "\n-----END CERTIFICATE-----"
        )
        assert open_id_connect_auth.certs == {
            "bKID": B_KEY,
            "cKID": C_KEY,
        }

    # Step 3
    open_id_connect_auth = OpenIDConnectAuth()
    open_id_connect_auth.start()
    open_id_connect_auth.certs = {
        "aKID": A_KEY,
        "cKID": C_KEY,
    }
    certs = {
        "keys": [
            {"kid": "bKID", "x5c": [B_KEY], "use": "sig"},
            {"kid": "cKID", "x5c": [C_KEY], "use": "sig"},
        ]
    }
    with requests_mock.Mocker() as m:
        m.get(
            "https://keycloak.linphone.org:8443/realms/belledonne-communications/protocol/openid-connect/certs",
            json=certs,
        )
        assert await open_id_connect_auth.getCertForKID("dKID") is None
        assert open_id_connect_auth.certs == {
            "bKID": B_KEY,
            "cKID": C_KEY,
        }
