# Copyright (C) 2010-2024 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

from fastapi import HTTPException
from lxml import etree as LET
import logging

logger = logging.getLogger(__name__)


class XMLChecker:
    """
    Class to check an XML representation with XML schema
    """

    XSD_XCON_CCMP_PATH = "xml_schema/xcon-ccmp.xsd"

    def __init__(self):
        logger.debug("Create a new XML Checker")
        try:
            self._ccmpValidator = LET.XMLSchema(file=self.XSD_XCON_CCMP_PATH)
        except:
            logger.error(f"Could load XML Schema at path '{self.XSD_XCON_CCMP_PATH}'")
            raise HTTPException(detail="Error while loading XML Schema for verification", status_code=500)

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
            res = self._ccmpValidator.validate(xml) == True
            strError = ""
            if not res:
                for error in self._ccmpValidator.error_log:
                    errorLine: str = str(error.line)
                    errorMessage: str = str(error.message)
                    strError += f"l.{errorLine}: {errorMessage}"
                    logger.warning(f"Find error in the XML Element {xml}: {error.message}")
            return (res, strError)
        except:
            logger.error("An error has been release when validating the XML with the XSD schema")
            raise HTTPException(detail="Error", status_code=500)
