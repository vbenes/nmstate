# SPDX-License-Identifier: Apache-2.0

import copy
import ipaddress
import os

from libnmstate.schema import Interface
from libnmstate.schema import InterfaceIPv6
from libnmstate.schema import Route


def ipv6_available():
    """
    NMSTATE_TEST_SKIP_IPV6=1 forces IPv6 to be considered unavailable, =0
    forces available. Otherwise IPv6 is unavailable when the kernel IPv6
    stack is missing (ipv6.disable=1, CONFIG_IPV6=n) or IPv6 is disabled by
    sysctl.
    """
    forced = os.getenv("NMSTATE_TEST_SKIP_IPV6")
    if forced is not None:
        return forced != "1"
    try:
        with open("/proc/sys/net/ipv6/conf/all/disable_ipv6") as fd:
            return fd.read().strip() != "1"
    except FileNotFoundError:
        return False


IPV6_AVAILABLE = ipv6_available()


def dual_stack_iface(iface_state):
    """
    Return the interface state unchanged when IPv6 is available, otherwise
    with IPv6 disabled, so shared dual-stack states can be used on hosts
    without IPv6.
    """
    if IPV6_AVAILABLE:
        return iface_state
    iface_state = copy.deepcopy(iface_state)
    if Interface.IPV6 in iface_state:
        iface_state[Interface.IPV6] = {InterfaceIPv6.ENABLED: False}
    return iface_state


def dual_stack_ifaces(iface_states):
    return [dual_stack_iface(i) for i in iface_states]


def dual_stack_routes(routes):
    """
    Return the routes unchanged when IPv6 is available, otherwise without the
    IPv6 ones.
    """
    if IPV6_AVAILABLE:
        return routes
    return [
        r
        for r in routes
        if ipaddress.ip_network(r[Route.DESTINATION]).version == 4
    ]


def dual_stack_dns_servers(servers):
    """
    Return the DNS servers unchanged when IPv6 is available, otherwise without
    the IPv6 ones.
    """
    if IPV6_AVAILABLE:
        return servers
    return [s for s in servers if ipaddress.ip_address(s).version == 4]
