# Copyright (c) 2026 Warsaw University of Technology
# This file is licensed under the MIT License.
# See the LICENSE.txt file in the root of the repository for full details.

"""
CoAP code module tests.
"""

import pytest

from emtorch.coap.code import (
    code_message,
    code_reports_success,
    code_short_string,
    code_to_string,
    decode_code,
)


@pytest.mark.parametrize(
    ("octet", "expected"),
    [
        (0x00, (0, 0)),
        (0x01, (0, 1)),
        (0x45, (2, 5)),
        (0x5F, (2, 31)),
        (0x84, (4, 4)),
        (0xA0, (5, 0)),
        (0xE2, (7, 2)),
        (0xFF, (7, 31)),
    ],
)
def test_decode_code_splits_class_and_detail(
    octet: int, expected: tuple[int, int]
) -> None:
    assert decode_code(octet) == expected


def test_decode_code_ignores_bits_above_octet() -> None:
    assert decode_code(0x145) == (2, 5)


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ((0, 1), "0.01"),
        ((2, 5), "2.05"),
        ((2, 31), "2.31"),
        ((4, 4), "4.04"),
        ((5, 0), "5.00"),
    ],
)
def test_code_short_string_pads_detail_to_two_digits(
    code: tuple[int, int], expected: str
) -> None:
    assert code_short_string(code) == expected


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ((0, 0), "REQUEST: EMPTY"),
        ((0, 1), "REQUEST: GET"),
        ((0, 7), "REQUEST: iPATCH"),
        ((2, 5), "SUCCESS: Content"),
        ((2, 31), "SUCCESS: Continue"),
        ((4, 4), "CLIENT ERROR: Not Found"),
        ((4, 15), "CLIENT ERROR: Unsupported Content-Format"),
        ((5, 3), "SERVER ERROR: Service unavailable"),
        ((7, 2), "SIGNALING: Ping"),
    ],
)
def test_code_message_describes_known_codes(
    code: tuple[int, int], expected: str
) -> None:
    assert code_message(code) == expected


def test_code_message_marks_unknown_detail_in_known_class() -> None:
    assert code_message((4, 7)) == "CLIENT ERROR: -unknown-"


@pytest.mark.parametrize("clazz", [1, 3, 6])
def test_code_message_marks_unknown_class(clazz: int) -> None:
    assert code_message((clazz, 0)) == "UNKNOWN: -unknown-"


def test_code_to_string_combines_short_string_and_message() -> None:
    assert code_to_string((2, 5)) == "2.05 (SUCCESS: Content)"


def test_code_to_string_handles_unknown_code() -> None:
    assert code_to_string((3, 1)) == "3.01 (UNKNOWN: -unknown-)"


def test_decoded_octet_converts_to_string() -> None:
    assert code_to_string(decode_code(0x84)) == "4.04 (CLIENT ERROR: Not Found)"


@pytest.mark.parametrize("detail", [1, 2, 3, 4, 5, 31])
def test_code_reports_success_for_class_2(detail: int) -> None:
    assert code_reports_success((2, detail))


@pytest.mark.parametrize("code", [(0, 1), (4, 4), (5, 0), (7, 2), (3, 0)])
def test_code_reports_success_false_for_other_classes(code: tuple[int, int]) -> None:
    assert not code_reports_success(code)
