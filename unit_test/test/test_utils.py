# Copyright (C) 2010-2026 Belledonne Communications SARL SPDX-License-Identifier: AGPL-3.0-or-later

from test.utils import compare_two_xml_str
import pytest


def test_compare_two_xml_str():
    """
    Test the function used to compare the XML elements
    - Case 01 : Not same first tag
    - Case 02 : Not same second tag
    - Case 03 : Not same first tag text
    - Case 04 : Not same second tag text
    - Case 05 : One with children, the other without
    - Case 06 : Missing a children
    - Case 06 : Not same number a same element
    - Case 07 : Not same number a same element but same number of children
    - Case 08 : Same number of a same element but not with the same tags
    - Case 09 : Same number of a same element but not with the same text
    - Case 10 : First elements does not have the same attributes
    - Case 11 : One element have text, the other not
    - Case 12 : One element have text, the other childrens
    - Case 13 : Multiple line text not the same
    - Case 14 : Mutilple line text not the same with ignore a line
    - Case 15 : Multiple line text same except one with ignore line
    - Case 98: Not same order of attributes
    - Case 99 : Not same indentation
    """

    # Case 01
    firstXML = """<toto>salut</toto>"""
    secondXML = """<tata>salut</tata>"""

    with pytest.raises(AssertionError) as aerr:
        compare_two_xml_str(firstXML, secondXML)
    assert aerr.value.args == (
        "toto and tata does not have the same tag: 'toto' != 'tata'",
    )

    # Case 02
    firstXML = """<hello><toto>salut</toto></hello>"""
    secondXML = """<hello><tata>salut</tata></hello>"""

    with pytest.raises(AssertionError) as aerr:
        compare_two_xml_str(firstXML, secondXML)
    assert aerr.value.args == (
        "hello elements does not have the same number of children '<toto []>': 1 != 0",
    )

    # Case 03
    firstXML = """<toto>salut</toto>"""
    secondXML = """<toto>hello</toto>"""

    with pytest.raises(AssertionError) as aerr:
        compare_two_xml_str(firstXML, secondXML)
    assert aerr.value.args == (
        "toto elements does not have the same text: 'salut' != 'hello'",
    )

    # Case 04
    firstXML = """<my><toto>salut</toto></my>"""
    secondXML = """<my><toto>hello</toto></my>"""

    with pytest.raises(AssertionError) as aerr:
        compare_two_xml_str(firstXML, secondXML)
    assert aerr.value.args == (
        "toto elements does not have the same text: 'salut' != 'hello'",
    )

    # Case 05
    firstXML = """<my><toto>salut</toto></my>"""
    secondXML = """<my></my>"""

    with pytest.raises(AssertionError) as aerr:
        compare_two_xml_str(firstXML, secondXML)
    assert aerr.value.args == (
        "my elements does not have the same number of children: 1 != 0",
    )

    # Case 06
    firstXML = """<my><entry>hello</entry></my>"""
    secondXML = """<my><entry>hello</entry><entry>world</entry></my>"""

    with pytest.raises(AssertionError) as aerr:
        compare_two_xml_str(firstXML, secondXML)
    assert aerr.value.args == (
        "my elements does not have the same number of children: 1 != 2",
    )

    # Case 07
    firstXML = """<my><entry>hello</entry><toto/><toto/></my>"""
    secondXML = """<my><entry>hello</entry><entry>world</entry><toto/></my>"""

    with pytest.raises(AssertionError) as aerr:
        compare_two_xml_str(firstXML, secondXML)
    assert aerr.value.args == (
        "my elements does not have the same number of children '<entry []>': 1 != 2",
    )

    # Case 08
    firstXML = """<my><entry id='1'>hello</entry><entry id='2'>world</entry></my>"""
    secondXML = """<my><entry id='1'>hello</entry><entry id='3'>world</entry></my>"""

    with pytest.raises(AssertionError) as aerr:
        compare_two_xml_str(firstXML, secondXML)
    assert aerr.value.args == (
        "my elements does not have the same number of children '<entry [('id', '2')]>': 1 != 0",
    )

    # Case 09
    firstXML = """<my><entry>hello</entry><entry>world</entry></my>"""
    secondXML = """<my><entry>hello</entry><entry>france</entry></my>"""

    with pytest.raises(AssertionError) as aerr:
        compare_two_xml_str(firstXML, secondXML)
    assert aerr.value.args == (
        """entry elements does not have the same text: 'hello' != 'france'entry elements does not have the same text: 'world' != 'hello'entry elements does not have the same text: 'world' != 'france'""",
    )

    # Case 10
    firstXML = """<toto self="my">salut</toto>"""
    secondXML = """<toto self="you">salut</toto>"""
    with pytest.raises(AssertionError) as aerr:
        compare_two_xml_str(firstXML, secondXML)
    assert aerr.value.args == (
        "toto elements does not have the same attributes: [('self', 'my')] != [('self', 'you')]",
    )

    # Case 11
    firstXML = """<my><toto>salut</toto></my>"""
    secondXML = """<my><toto></toto></my>"""

    with pytest.raises(AssertionError) as aerr:
        compare_two_xml_str(firstXML, secondXML)
    assert aerr.value.args == ("toto elements does have both text or both not text",)

    # Case 12
    firstXML = """<my><toto>salut</toto></my>"""
    secondXML = """<my><toto><salut/></toto></my>"""

    with pytest.raises(AssertionError) as aerr:
        compare_two_xml_str(firstXML, secondXML)
    assert aerr.value.args == ("toto elements does have both text or both not text",)

    # Case 13
    firstXML = """<my><toto>salut
    comment
    ca va ?</toto></my>"""
    secondXML = """<my><toto>salut
    comment ca
    va ?</toto></my>"""

    with pytest.raises(AssertionError) as aerr:
        compare_two_xml_str(firstXML, secondXML)
    assert aerr.value.args == (
        "toto elements does not have the same text: 'salut\n"
        "    comment\n"
        "    ca va ?' != 'salut\n"
        "    comment ca\n"
        "    va ?'",
    )

    # Case 14
    firstXML = """<my><toto>salut
    comment
    ca va ?</toto></my>"""
    secondXML = """<my><toto>salut
    comment ca
    NOT_TO_COMPARE</toto></my>"""

    with pytest.raises(AssertionError) as aerr:
        compare_two_xml_str(firstXML, secondXML)
    assert aerr.value.args == (
        "toto elements does not have the same text: 'salut\n"
        "    comment\n"
        "    ca va ?' != 'salut\n"
        "    comment ca\n"
        "    NOT_TO_COMPARE'",
    )

    # Case 15
    firstXML = """<my><toto>salut
    comment ca
    va ?</toto></my>"""
    secondXML = """<my><toto>salut
    NOT_TO_COMPARE ca
    va?</toto></my>"""

    compare_two_xml_str(firstXML, secondXML)

    # Case 98
    firstXML = """
    <cars>
        <lotus>
            exige
            <elise>S1</elise>
            <elise>S2</elise>
            <elise>S3</elise>
        </lotus>
        <porsche>
            <la911 type='991'>GT3RS</la911>
            <la911 type='992'>Targa 4S</la911>
            <cayman>S</cayman>
        </porsche>
    </cars>"""

    secondXML = """
    <cars>
        <porsche>
            <la911 type='992'>Targa 4S</la911>
            <la911 type='991'>GT3RS</la911>
            <cayman>S</cayman>
        </porsche>
        <lotus>
            exige
            <elise>S2</elise>
            <elise>S1</elise>
            <elise>S3</elise>
        </lotus>
    </cars>"""
    compare_two_xml_str(firstXML, secondXML)

    # Case 99
    firstXML = """<salut>
    <ca>va?</ca></salut>"""
    secondXML = """<salut>
        <ca>va?</ca>
    </salut>"""
    compare_two_xml_str(firstXML, secondXML)
