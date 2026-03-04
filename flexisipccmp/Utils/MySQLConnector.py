# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import logging
from typing import Union
import mysql.connector

logger = logging.getLogger(__name__)

CONNECTION_TIMEOUT = 10000


class MySQLConnector:
    def __init__(
        self,
        user: str,
        password: str,
        database: str,
        host: Union[str, None] = None,
        port: Union[str, None] = None,
    ):
        logger.debug("Creating a new MySQLConnector")
        connectorKwargs = {
            "user": user,
            "database": database,
            "password": password,
        }
        if host is not None:
            connectorKwargs["host"] = host
        if port is not None:
            connectorKwargs["port"] = port

        self.cnx = mysql.connector.connect(
            **connectorKwargs, connection_timeout=CONNECTION_TIMEOUT
        )

    def executeQuery(self, query: str, **kwargs: str):
        logger.debug("Execute query '%s' with args %s", query, kwargs)
        try:
            cursor = self.cnx.cursor()
            # Do query
            cursor.execute(query.format(**kwargs))

            res = cursor.fetchall()
            cursor.close()
            return res
        except Exception as exc:
            logger.warning(
                "Error while executing query '%s' with args %s", query, kwargs
            )
            raise exc

    # https://www.geeksforgeeks.org/python/destructors-in-python/
    def __del__(self):
        logger.debug("Destructing MySQLConnector")
        self.cnx.close()
