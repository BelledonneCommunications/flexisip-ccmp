# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

from abc import ABC, abstractmethod
from typing import Callable, Union


class AuthMethod(ABC):
    @abstractmethod
    def get_auth_dependency(self) -> Callable[[], Union[tuple[str, str], None]]:
        pass
