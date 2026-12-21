# Copyright (c) 2026 Warsaw University of Technology
# This file is licensed under the MIT License.
# See the LICENSE.txt file in the root of the repository for full details.

"""
Signal configuration tests.
"""

import signal
from typing import Any

import pytest
from pydantic import TypeAdapter, ValidationError

from emtorch.config.signal import Signal, parse_signal


@pytest.mark.parametrize(
    "value",
    [signal.SIGTERM, int(signal.SIGTERM), "SIGTERM"],
    ids=["signal", "int", "name"],
)
def test_parse_signal_accepts_supported_values(value: Any) -> None:
    assert parse_signal(value) is signal.SIGTERM


def test_parse_signal_rejects_unknown_name() -> None:
    with pytest.raises(ValueError, match="Invalid signal name: SIGNOPE"):
        parse_signal("SIGNOPE")


def test_parse_signal_rejects_unknown_number() -> None:
    with pytest.raises(ValueError):
        parse_signal(1000)


@pytest.mark.parametrize("value", [1.5, None, [15]])
def test_parse_signal_rejects_unsupported_type(value: Any) -> None:
    with pytest.raises(TypeError, match="Unsupported type for Signal"):
        parse_signal(value)


def test_signal_type_validates_name() -> None:
    adapter = TypeAdapter[signal.Signals](Signal)

    assert adapter.validate_python("SIGKILL") is signal.SIGKILL


@pytest.mark.parametrize("value", ["SIGNOPE", 1000])
def test_signal_type_reports_invalid_value(value: Any) -> None:
    adapter = TypeAdapter[signal.Signals](Signal)

    with pytest.raises(ValidationError):
        adapter.validate_python(value)
