# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

from fastapi import HTTPException
from lxml import etree as LET
import logging
from threading import Lock

logger = logging.getLogger(__name__)


class XMLChecker(object):
    """
    Class to check an XML representation with XML schema
    """

    _instance = None
    _ccmpValidator: LET.XMLSchema
    _lock: Lock = Lock()

    XSD_XCON_CCMP_PATH = "xml_schema/xcon-ccmp.xsd"

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                logger.debug("Create a new XML Checker")
                cls._instance = super(XMLChecker, cls).__new__(cls)
                try:
                    cls._ccmpValidator = LET.XMLSchema(file=cls.XSD_XCON_CCMP_PATH)
                except Exception as e:
                    logger.error(
                        f"Could load XML Schema at path '{cls.XSD_XCON_CCMP_PATH}'"
                    )
                    raise HTTPException(
                        detail="Error while loading XML Schema for verification",
                        status_code=500,
                    ) from e
        return cls._instance

    def check_xml_etree(self, xml: LET._Element) -> tuple[bool, str]:
        """
        Check that an XML validate the XML Schema

        Parameters :
        - xml : An etree.Element representation of the XML to check

        Return: A tuple containing
        - A boolean telling if the XML valid, True if is validate, False otherwise
        - A string containing the error message if an error append
        """
        logger.debug(f"Check the XML ELement: {xml}")
        try:
            res = self._ccmpValidator.validate(xml)
            strError = ""
            if not res:
                for error in self._ccmpValidator.error_log:
                    errorLine: str = str(error.line)
                    errorMessage: str = str(error.message)
                    strError += f"l.{errorLine}: {errorMessage}"
                    logger.warning(
                        f"Find error in the XML Element {xml}: {error.message}"
                    )
            return (res, strError)
        except Exception as e:
            logger.error(
                "An error has been release when validating the XML with the XSD schema"
            )
            raise HTTPException(detail="Error", status_code=500) from e
