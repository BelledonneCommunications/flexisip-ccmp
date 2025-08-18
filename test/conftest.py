# Copyright (C) 2010-2025 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

from test.utils import (
    end_test_config,
    init_test_config,
    init_data_base,
    init_logs,
    save_actual_config,
    update_valid_token,
)
import pytest


def pytest_sessionstart(session):
    """
    Called before run tests
    """
    update_valid_token()
    save_actual_config()
    init_test_config()
    init_logs()


def pytest_sessionfinish(session, exitstatus):
    """
    Called at the end of all tests
    """
    end_test_config()


@pytest.fixture(scope="function", autouse=True)
def set_data_base():
    """
    Init database before each test
    """
    init_data_base()
