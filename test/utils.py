# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

import os
from pathlib import Path
import shutil
from typing import Any
import re
import json
from keycloak import KeycloakOpenID
from lxml import etree as LET

path = os.path.dirname(os.path.abspath(__file__))


def get_file_content_as_string(path_file: str) -> str:
    return open(path_file, encoding="utf-8").read()


def get_file_content_as_json_dict(path_file: str) -> dict[Any, Any]:
    return json.load(open(path_file, encoding="utf-8"))


def compare_two_xml_str(first: str, second: str) -> bool:
    try:
        first_xml = LET.fromstring(re.sub(r"<\?xml.*\?>", "", first))
        second_xml = LET.fromstring(re.sub(r"<\?xml.*\?>", "", second))
        comparison = compare_two_xml_element(first_xml, second_xml)
        if comparison[0]:
            return True
        else:
            raise AssertionError(comparison[1])
    except AssertionError as e:
        raise e
    except Exception as e:
        raise AssertionError(str(e)) from e


def compare_two_xml_element(
    first: LET._Element, second: LET._Element
) -> tuple[bool, str]:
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
        first_text_lines = first.text.strip().splitlines()
        second_text_lines = second.text.strip().splitlines()
        if len(first_text_lines) != len(second_text_lines):
            return (
                False,
                f"{first.tag} elements does not have the same text: '{first.text}' != '{second.text}'",
            )
        for index, first_line in enumerate(first_text_lines):
            second_line = second_text_lines[index]
            if "NOT_TO_COMPARE" in first_line or "NOT_TO_COMPARE" in second_line:
                break
            if first_line.strip() != second_line.strip():
                return (
                    False,
                    f"{first.tag} elements does not have the same text: '{first.text}' != '{second.text}'",
                )

    # Compare children
    first_children = list(first)
    second_children = list(second)
    if len(first_children) != len(second_children):
        return (
            False,
            f"{first.tag} elements does not have the same number of children: {len(first_children)} != {len(second_children)}",
        )

    res: tuple[bool, str] = (True, "")
    while len(first_children) != 0:
        # Get element of first children
        child = first_children.pop(0)
        # Find all element that have the same tag and attributes in the first children list
        first_same_children = [child]
        i = 0
        while i < len(first_children):
            other_child = first_children[i]
            if child.tag == other_child.tag and list(child.items()) == list(
                other_child.items()
            ):
                first_same_children.append(first_children.pop(i))
            else:
                i += 1
        # Find all element that have the same tag and attributes in the second children list
        second_same_children: list[LET._Element] = []
        i = 0
        while i < len(second_children):
            second_child = second_children[i]
            if child.tag == second_child.tag and list(child.items()) == list(
                second_child.items()
            ):
                second_same_children.append(second_children.pop(i))
            else:
                i += 1
        # Compare len of both sameChildren list
        if len(first_same_children) != len(second_same_children):
            raise AssertionError(
                f"{first.tag} elements does not have the same number of children '<{child.tag} {child.items()}>': {len(first_same_children)} != {len(second_same_children)}"
            )
        # Compare children
        for first_element in first_same_children:
            second_res: tuple[bool, str] = (False, "")
            for second_element in second_same_children:
                comp = compare_two_xml_element(first_element, second_element)
                second_res = (second_res[0] or comp[0], second_res[1] + comp[1])
            res = (res[0] and second_res[0], res[1] + second_res[1])
    return res


# -----------------------------------------
# ----------------- TOKEN -----------------
# -----------------------------------------

valid_token: str


def update_valid_token() -> None:

    # Configure client
    keycloak_openid = KeycloakOpenID(
        server_url="https://keycloak.linphone.org:8443/",
        client_id="linphone",
        realm_name="belledonne-communications",
    )

    token: dict[str, Any] = keycloak_openid.token(
        "ajorgensen_test_01", "7myK8OJqnIX$7@Ko"
    )

    global valid_token

    valid_token = str(token["access_token"])


def get_valid_token() -> str:

    return valid_token


# -----------------------------------------
# --------------- DATA BASE ---------------
# -----------------------------------------


def save_actual_config() -> None:
    os.rename(
        path + "/../flexisipccmp/flexisipCCMP.conf",
        path + "/../flexisipccmp/flexisipCCMP.conf.save",
    )


def init_test_config(path_file: str = "/init_tests/flexisipCCMP.conf") -> None:
    print(f"Init config with {path + path_file}")
    shutil.copyfile(path + path_file, path + "/../flexisipccmp/flexisipCCMP.conf")


def init_logs() -> None:
    Path(path + "/../logs").mkdir(parents=True, exist_ok=True)
    Path(path + "/../test_logs/").mkdir(parents=True, exist_ok=True)


def init_data_base() -> None:
    Path(path + "/../test_database/").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(
        path + "/init_tests/save_db/linphone.db", path + "/../test_database/linphone.db"
    )


def end_test_config() -> None:
    os.remove(path + "/../flexisipccmp/flexisipCCMP.conf")
    os.rename(
        path + "/../flexisipccmp/flexisipCCMP.conf.save",
        path + "/../flexisipccmp/flexisipCCMP.conf",
    )
