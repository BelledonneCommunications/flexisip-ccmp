# Copyright (C) 2010-2025 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

from flexisipccmp.Routers.Authentication.AuthMethod import AuthMethod
from flexisipccmp.Utils.ConfigUtils import AppConfig


class NoAuth(AuthMethod):

    def get_auth_dependency(self):
        async def callback():
            return None
        return callback