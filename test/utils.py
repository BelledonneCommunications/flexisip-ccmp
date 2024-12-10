# Copyright (C) 2010-2024 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import os
from pathlib import Path
import shutil
from typing import Any
import re
from keycloak import KeycloakOpenID
from lxml import etree as LET
import json

path = os.path.dirname(os.path.abspath(__file__))


def getFileContentAsString(path: str) -> str:
    return open(path).read()


def getFileContentAsJSONDict(path: str) -> dict[Any, Any]:
    return json.load(open(path))


def compareTwoXMLStr(first: str, second: str) -> bool:
    try:
        firstXML = LET.fromstring(re.sub(r"<\?xml.*\?>", "", first))
        secondXML = LET.fromstring(re.sub(r"<\?xml.*\?>", "", second))
        comparison = compareTwoXMLElement(firstXML, secondXML)
        if comparison[0]:
            return True
        else:
            raise AssertionError(comparison[1])
    except AssertionError as e:
        raise e
    except Exception as e:
        raise AssertionError(e.__str__())


def compareTwoXMLElement(first: LET._Element, second: LET._Element) -> tuple[bool, str]:
    """
    ! Function un-optimized (complexity: o(n^2)) !
    """
    # Compare tags
    if first.tag != second.tag:
        return (
            False,
            f"{first.tag} and {second.tag} does not have the same tag: '{first.tag}' != '{second.tag}'",
        )
    # Compare attributes
    if list(first.items()) != list(second.items()):
        return (
            False,
            f"{first.tag} elements does not have the same attributes: {first.items()} != {second.items()}",
        )

    # Compare text
    if (first.text and first.text.strip() and not second.text) or (
        not first.text and second.text and second.text.strip()
    ):
        return (
            False,
            f"{first.tag} elements does have both text or both not text",
        )
    
    if first.text and second.text:
        firstTextLines = first.text.strip().splitlines()
        secondTextLines = second.text.strip().splitlines()
        if len(firstTextLines) != len(secondTextLines):
            return (
                False,
                f"{first.tag} elements does not have the same text: '{first.text}' != '{second.text}'",
            )
        for index, firstLine in enumerate(firstTextLines):
            secondLine = secondTextLines[index]
            if "NOT_TO_COMPARE" in firstLine or "NOT_TO_COMPARE" in secondLine:
                break
            if firstLine.strip() != secondLine.strip() :
                return (
                    False,
                    f"{first.tag} elements does not have the same text: '{first.text}' != '{second.text}'",
                )

    # Compare childrens
    firstChildrens = list(first)
    secondChildrens = list(second)
    if len(firstChildrens) != len(secondChildrens):
        return (
            False,
            f"{first.tag} elements does not have the same number of children: {len(firstChildrens)} != {len(secondChildrens)}",
        )

    res: tuple[bool, str] = (True, "")
    while len(firstChildrens) != 0:
        # Get element of first children
        children = firstChildrens.pop(0)
        # Find all element that have the same tag and attributes in the first children list
        firstSameChildrens = [children]
        i = 0
        while i < len(firstChildrens):
            otherChildren = firstChildrens[i]
            if children.tag == otherChildren.tag and list(children.items()) == list(otherChildren.items()):
                firstSameChildrens.append(firstChildrens.pop(i))
            else:
                i += 1
        # Find all element that have the same tag and attributes in the second children list
        secondSameChildrens: list[LET._Element] = []
        i = 0
        while i < len(secondChildrens):
            secondChildren = secondChildrens[i]
            if children.tag == secondChildren.tag and list(children.items()) == list(secondChildren.items()):
                secondSameChildrens.append(secondChildrens.pop(i))
            else:
                i += 1
        # Compare len of both sameChildren list
        if len(firstSameChildrens) != len(secondSameChildrens):
            raise AssertionError(
                f"{first.tag} elements does not have the same number of children '<{children.tag} {children.items()}>': {len(firstSameChildrens)} != {len(secondSameChildrens)}"
            )
        # Compare children
        for firstElement in firstSameChildrens:
            secondRes: tuple[bool, str] = (False, "")
            for secondElement in secondSameChildrens:
                comp = compareTwoXMLElement(firstElement, secondElement)
                secondRes = (secondRes[0] or comp[0], secondRes[1] + comp[1])
            res = (res[0] and secondRes[0], res[1] + secondRes[1])
    return res


# -----------------------------------------
# ----------------- TOKEN -----------------
# -----------------------------------------


valid_token: str


def updateValidToken() -> None:

    # Configure client
    keycloak_openid = KeycloakOpenID(
        server_url="https://keycloak.linphone.org:8443/",
        client_id="linphone",
        realm_name="belledonne-communications",
    )

    token: dict[str, Any] = keycloak_openid.token("ajorgensen_test_01", "7myK8OJqnIX$7@Ko")

    global valid_token

    valid_token = str(token["access_token"])


def getValidToken() -> str:

    return valid_token


# -----------------------------------------
# --------------- DATA BASE ---------------
# -----------------------------------------


def initConf() -> None:
    os.rename(path + "/../flexisipccmp/flexisipCCMP.conf", path + "/../flexisipccmp/flexisipCCMP.conf.save")
    shutil.copyfile(path + "/init_tests/flexisipCCMP.conf", path + "/../flexisipccmp/flexisipCCMP.conf")


def initLogs() -> None:
    Path(path + "/../test_logs/").mkdir(parents=True, exist_ok=True)


def initDataBase() -> None:
    Path(path + "/../test_database/").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(path + "/init_tests/save_db/linphone.db", path + "/../test_database/linphone.db")


def endConf() -> None:
    os.remove(path + "/../flexisipccmp/flexisipCCMP.conf")
    os.rename(path + "/../flexisipccmp/flexisipCCMP.conf.save", path + "/../flexisipccmp/flexisipCCMP.conf")
