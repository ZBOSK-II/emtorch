# Copyright (c) 2026 Warsaw University of Technology
# This file is licensed under the MIT License.
# See the LICENSE.txt file in the root of the repository for full details.

"""
RunPolicy tests.
"""

from types import SimpleNamespace
from typing import Any, cast

import pytest

from emtorch.subtasks import (
    AlwaysRunPolicy,
    NeverRunPolicy,
    OnceRunPolicy,
    PerDataRunPolicy,
    RunMode,
    RunPolicy,
    SubTaskContext,
)


def _context(data_id: str = "a.bin") -> SubTaskContext:
    case = SimpleNamespace(data=SimpleNamespace(identifier=data_id))
    return cast(SubTaskContext, SimpleNamespace(case=case))


def _decisions(policy: RunPolicy, data_ids: list[str]) -> list[bool]:
    return [policy.should_run(_context(d)) for d in data_ids]


@pytest.mark.parametrize(
    "mode, policy_type",
    [
        (RunMode.ALWAYS, AlwaysRunPolicy),
        (RunMode.NEVER, NeverRunPolicy),
        (RunMode.ONCE, OnceRunPolicy),
        (RunMode.PER_DATA, PerDataRunPolicy),
    ],
)
def test_policy_created_from_mode(mode: RunMode, policy_type: type) -> None:
    assert isinstance(RunPolicy.from_mode(mode), policy_type)


def test_unknown_mode_is_rejected() -> None:
    with pytest.raises(ValueError, match="Unknown RunMode"):
        RunPolicy.from_mode(cast(Any, "sometimes"))


@pytest.mark.parametrize("value", ["per_data", "per-data"])
def test_per_data_mode_accepts_both_spellings(value: str) -> None:
    assert RunMode(value) == RunMode.PER_DATA


def test_from_mode_creates_independent_policies() -> None:
    first = RunPolicy.from_mode(RunMode.ONCE)
    second = RunPolicy.from_mode(RunMode.ONCE)

    assert first.should_run(_context())
    assert second.should_run(_context())


def test_always_runs_every_time() -> None:
    assert _decisions(AlwaysRunPolicy(), ["a", "a", "b"]) == [True, True, True]


def test_never_runs() -> None:
    assert _decisions(NeverRunPolicy(), ["a", "a", "b"]) == [False, False, False]


def test_once_runs_only_first_time_regardless_of_data() -> None:
    assert _decisions(OnceRunPolicy(), ["a", "a", "b"]) == [True, False, False]


def test_per_data_runs_once_for_each_data_in_aabb_order() -> None:
    decisions = _decisions(PerDataRunPolicy(), ["a", "a", "b", "b"])

    assert decisions == [True, False, True, False]


def test_per_data_runs_once_for_each_data_in_abab_order() -> None:
    decisions = _decisions(PerDataRunPolicy(), ["a", "b", "a", "b"])

    assert decisions == [True, True, False, False]
