# Copyright (c) 2026 Warsaw University of Technology
# This file is licensed under the MIT License.
# See the LICENSE.txt file in the root of the repository for full details.

"""
Configuration documentation generator tests.
"""

import re
import string
import typing
from typing import Annotated

import pytest
from pydantic import BaseModel, Field

from emtorch.config import Doc, configclass
from emtorch.config.docgen import FieldDescription, fields_descriptions
from emtorch.config.net import NetworkAddress
from emtorch.config.signal import Signal
from emtorch.config.ssh import ConnectionConfig


class Custom:
    pass


@configclass
class Config:
    documented: Annotated[int, Doc("an int")] = 3
    undocumented: Annotated[float, "not a Doc"]
    flag: bool = False
    text: str
    bare_list: list  # type: ignore[type-arg]
    typing_list: typing.List  # type: ignore[type-arg]
    int_list: list[int]
    optional: int | None = None
    template: string.Template
    signal: Signal
    optional_signal: Signal | None
    pattern: re.Pattern[str]
    address: NetworkAddress
    connection: ConnectionConfig
    forward: "Custom"
    custom: Custom


@configclass
class AmbiguousConfig:
    either: int | str


class Model(BaseModel):
    described: int = Field(description="native")
    plain: int = Field(default=1)


@pytest.fixture(name="config_fields", scope="module")
def _config_fields() -> dict[str, FieldDescription]:
    return {f.name: f for f in fields_descriptions(Config)}


def test_fields_are_listed_in_definition_order() -> None:
    names = [f.name for f in fields_descriptions(Config)]

    assert names[:3] == ["documented", "undocumented", "flag"]
    assert names[-1] == "custom"


def test_description_and_default_are_taken_from_doc_and_field(
    config_fields: dict[str, FieldDescription],
) -> None:
    assert config_fields["documented"] == FieldDescription(
        name="documented", typename="int", description="an int", defaultvalue="3"
    )


def test_missing_description_and_default_are_empty(
    config_fields: dict[str, FieldDescription],
) -> None:
    assert config_fields["undocumented"] == FieldDescription(
        name="undocumented", typename="float", description="", defaultvalue=None
    )


@pytest.mark.parametrize(
    "name,typename",
    [
        ("flag", "boolean"),
        ("text", "string"),
        ("bare_list", "list"),
        ("typing_list", "list"),
        ("int_list", "list of int"),
        ("optional", "int"),
        ("template", "$-string"),
        ("signal", "string"),
        ("optional_signal", "string"),
        ("pattern", "regex"),
        ("address", "host: string, port: int"),
        (
            "connection",
            "host: string, port: int (22), username: string, password: string",
        ),
        ("forward", "Custom"),
        ("custom", "Custom"),
    ],
)
def test_type_names(
    config_fields: dict[str, FieldDescription], name: str, typename: str
) -> None:
    assert config_fields[name].typename == typename


def test_native_field_description_is_used() -> None:
    fields = {f.name: f for f in fields_descriptions(Model)}

    assert fields["described"] == FieldDescription(
        name="described", typename="int", description="native", defaultvalue=None
    )
    assert fields["plain"] == FieldDescription(
        name="plain", typename="int", description="", defaultvalue="1"
    )


def test_unions_of_multiple_types_are_rejected() -> None:
    with pytest.raises(TypeError, match="Unions of multiple types are not supported"):
        list(fields_descriptions(AmbiguousConfig))
