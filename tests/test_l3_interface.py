import pytest

from l3_interface import addressing


@pytest.mark.parametrize("length,mask", [(8, "255.0.0.0"), (24, "255.255.255.0"), (30, "255.255.255.252"), (32, "255.255.255.255")])
def test_prefix_to_mask(length, mask):
    assert addressing.prefix_to_mask(length) == mask


def test_cidr_ok():
    assert addressing.interface_cidr("10.0.41.1", 30) == "10.0.41.1/30"
    assert addressing.interface_cidr("10.0.41.0", 31) == "10.0.41.0/31"  # RFC 3021 point-to-point


@pytest.mark.parametrize("addr", ["10.0.41.0", "10.0.41.3"])
def test_cidr_rejects_network_and_broadcast(addr):
    with pytest.raises(ValueError):
        addressing.interface_cidr(addr, 30)


@pytest.mark.parametrize(
    "ned,if_type,family",
    [
        ("cisco-iosxr-cli-7.52:cisco-iosxr-cli-7.52", "GigabitEthernet", "cisco-iosxr"),
        ("cisco-nx-cli-5.25:cisco-nx-cli-5.25", "Ethernet", "cisco-nx"),
        ("cisco-ios-cli-6.106:cisco-ios-cli-6.106", "Loopback", "cisco-ios-cli"),
    ],
)
def test_supported_types(ned, if_type, family):
    assert addressing.check_interface_type(ned, if_type) == family


def test_wrong_type_for_platform():
    with pytest.raises(ValueError, match="not valid on cisco-nx"):
        addressing.check_interface_type("cisco-nx-cli-5.25:cisco-nx-cli-5.25", "GigabitEthernet")


def test_unknown_ned():
    with pytest.raises(ValueError):
        addressing.ned_family("juniper-junos-nc-4.0")
