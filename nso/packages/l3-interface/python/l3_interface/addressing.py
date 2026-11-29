"""Pure helpers for the l3-interface service (no NSO imports, unit tested)."""

import ipaddress

# Which interface types each NED family accepts, keyed by a substring of the ned-id.
SUPPORTED_TYPES = {
    "cisco-iosxr": {"GigabitEthernet", "TenGigE", "Loopback"},
    "cisco-nx": {"Ethernet", "Loopback"},
    "cisco-ios-cli": {"GigabitEthernet", "Loopback"},
}


def prefix_to_mask(prefix_length):
    """24 -> '255.255.255.0'"""
    return str(ipaddress.IPv4Network(f"0.0.0.0/{int(prefix_length)}").netmask)


def interface_cidr(address, prefix_length):
    """Validate that the address is a usable host address and return 'a.b.c.d/len'."""
    iface = ipaddress.IPv4Interface(f"{address}/{int(prefix_length)}")
    net = iface.network
    if net.prefixlen < 31 and iface.ip in (net.network_address, net.broadcast_address):
        raise ValueError(f"{iface} is the network or broadcast address of {net}")
    return str(iface)


def ned_family(ned_id):
    for family in SUPPORTED_TYPES:
        if family in str(ned_id):
            return family
    raise ValueError(f"unsupported NED {ned_id}")


def check_interface_type(ned_id, if_type):
    family = ned_family(ned_id)
    if if_type not in SUPPORTED_TYPES[family]:
        allowed = ", ".join(sorted(SUPPORTED_TYPES[family]))
        raise ValueError(f"{if_type} is not valid on {family} devices (use one of: {allowed})")
    return family
