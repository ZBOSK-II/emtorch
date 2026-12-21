# Copyright (c) 2025-2026 Warsaw University of Technology
# This file is licensed under the MIT License.
# See the LICENSE.txt file in the root of the repository for full details.

"""
Subpackage representing context of the experiment.
"""

import asyncio
from typing import TYPE_CHECKING, Any, Self, cast

from ..case import Case
from ..results import ResultsCollector, ValuePoint
from ..results.collector import Collector

if TYPE_CHECKING:
    from types import TracebackType

    from ..arguments import Arguments
    from ..case import CaseInstance
    from ..config.loader import ConfigLoader


class DataRegistry:

    def __init__(self) -> None:
        self._data: dict[str, object] = {}

    def register(self, name: str, item: object) -> None:
        if name in self._data:
            raise RuntimeError(f"Data already registered: '{name}'")

        self._data[name] = item

    def get[T](self, data_type: type[T], name: str) -> T:
        if item := self._data.get(name):
            if isinstance(item, data_type):
                return item
            raise RuntimeError(f"Invalid data type for: '{name}'")
        raise RuntimeError(f"Unknown data: '{name}'")


class CollectorRegistry:

    def __init__(self, parent: Context):
        self._collectors: dict[str, Collector[ValuePoint]] = {}
        self._parent = parent

    def get[T: ValuePoint](self, data_type: type[T], name: str) -> Collector[T]:
        if item := self._collectors.get(name):
            return cast(Collector[T], item)

        result = Collector[T].create(name, self._parent.results, data_type)

        self._collectors[name] = cast(Collector[ValuePoint], result)
        return result


class Context:

    def __init__(self, config_raw: dict[str, Any], args: Arguments):
        self._data = DataRegistry()
        self._collectors = CollectorRegistry(self)
        # deferred, as importing omegaconf is slow and not needed by subtasks' configuration
        from ..config.loader import (  # pylint: disable=import-outside-toplevel
            ConfigLoader,
        )

        self._config_loader = ConfigLoader()
        self._config = self._config_loader.from_dict(Case.Config, config_raw)
        self._args = args
        self._mapping = self.config.mappings | args.mapping
        self._results = ResultsCollector(config_raw, args)
        self._first_case_executed = False
        self._experiment_ended = False

    @property
    def config(self) -> Case.Config:
        return self._config

    @property
    def config_loader(self) -> ConfigLoader:
        return self._config_loader

    @property
    def global_data(self) -> DataRegistry:
        return self._data

    @property
    def collectors(self) -> CollectorRegistry:
        return self._collectors

    @property
    def results(self) -> ResultsCollector:
        return self._results

    @property
    def arguments(self) -> Arguments:
        return self._args

    @property
    def mapping(self) -> dict[str, str]:
        return self._mapping

    @property
    def first_case_executed(self) -> bool:
        return self._first_case_executed

    def mark_first_case_executed(self) -> None:
        self._first_case_executed = True

    @property
    def experiment_ended(self) -> bool:
        return self._experiment_ended

    def end_experiment(self) -> None:
        self._experiment_ended = True

    def enter_case(self, case: CaseInstance) -> "CaseContext":
        return CaseContext(self, case)

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        exc_traceback: TracebackType | None,
    ) -> None:
        self.results.finish()


class CaseContext:
    def __init__(self, parent: Context, case: CaseInstance):
        self._parent = parent
        self._case = case
        self._data = DataRegistry()
        self._actions_ended = asyncio.Event()
        self._case_aborted = False
        self._mapping = parent.mapping | {
            "EMTORCH_CASE_ID": str(case.identifier),
            "EMTORCH_DATA_PATH": str(case.data.path),
            "EMTORCH_DATA_FILENAME": case.data.path.name,
        }

    @property
    def parent(self) -> Context:
        return self._parent

    @property
    def case(self) -> CaseInstance:
        return self._case

    @property
    def results(self) -> ResultsCollector:
        return self._parent.results

    @property
    def data(self) -> DataRegistry:
        return self._data

    @property
    def collectors(self) -> CollectorRegistry:
        return self.parent.collectors

    @property
    def mapping(self) -> dict[str, str]:
        return self._mapping

    @property
    def first_case_executed(self) -> bool:
        return self.parent.first_case_executed

    @property
    def case_aborted(self) -> bool:
        return self._case_aborted

    def abort_case(self) -> None:
        self._case_aborted = True

    async def wait_for_actions_ended(self) -> None:
        await self._actions_ended.wait()

    def notify_actions_ended(self) -> None:
        self._actions_ended.set()

    def __enter__(self) -> Self:
        self.results.add_case(self.case.identifier)
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        exc_traceback: TracebackType | None,
    ) -> None:
        self._parent.mark_first_case_executed()
