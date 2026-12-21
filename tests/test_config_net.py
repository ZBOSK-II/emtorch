# Copyright (c) 2026 Warsaw University of Technology
# This file is licensed under the MIT License.
# See the LICENSE.txt file in the root of the repository for full details.

"""
Network configuration tests.
"""

from emtorch.config.net import NetworkAddress


def test_as_tuple_returns_host_and_port() -> None:
    address = NetworkAddress(host="127.0.0.1", port=5683)

    assert address.as_tuple() == ("127.0.0.1", 5683)


def test_from_tuple_builds_address() -> None:
    address = NetworkAddress.from_tuple(("localhost", 1234))

    assert address == NetworkAddress(host="localhost", port=1234)


def test_tuple_round_trip_preserves_address() -> None:
    address = NetworkAddress(host="::1", port=5684)

    assert NetworkAddress.from_tuple(address.as_tuple()) == address
