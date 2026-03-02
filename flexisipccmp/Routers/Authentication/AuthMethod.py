# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Callable, Union

from flexisipccmp.Utils.ConfigUtils import AppConfig

class AuthMethod(ABC):

    @abstractmethod
    def get_auth_dependency(self) -> Callable[[],Union[tuple[str], None]]:
        pass

