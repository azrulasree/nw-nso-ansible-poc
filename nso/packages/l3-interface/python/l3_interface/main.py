"""NSO service callback for l3-interface (python-and-template service)."""

import ncs
from ncs.application import Service

from .addressing import check_interface_type, interface_cidr, prefix_to_mask


class ServiceCallbacks(Service):
    @Service.create
    def cb_create(self, tctx, root, service, proplist):
        device = root.devices.device[service.device]
        ned_id = device.device_type.cli.ned_id

        # Fail the transaction early with a clear message, before anything is sent.
        check_interface_type(ned_id, str(service.if_type))
        cidr = interface_cidr(service.ipv4_address, service.prefix_length)

        tvars = ncs.template.Variables()
        tvars.add("MASK", prefix_to_mask(service.prefix_length))
        tvars.add("CIDR", cidr)
        tvars.add("SHUTDOWN", "true" if service.admin_state == "down" else "false")
        self.log.info(f"l3-interface {service.name}: {service.device} {service.if_type}{service.if_id} {cidr}")

        ncs.template.Template(service).apply("l3-interface-template", tvars)


class Main(ncs.application.Application):
    def setup(self):
        self.log.info("l3-interface RUNNING")
        self.register_service("l3-interface-servicepoint", ServiceCallbacks)

    def teardown(self):
        self.log.info("l3-interface FINISHED")
