# Copyright (C) 2010-2024 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import pytest
from test.utils import endConf, initConf, initDataBase, initLogs, updateValidToken


def pytest_sessionstart(session):
    updateValidToken()
    initConf()
    initLogs()


def pytest_sessionfinish(session, exitstatus):
    endConf()


@pytest.fixture(scope="function", autouse=True)
def setDataBase():
    initDataBase()
