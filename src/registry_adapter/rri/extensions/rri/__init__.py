from registry_adapter.rri.extensions.rri.domain_members import DOMAIN_MEMBERS
from registry_adapter.rri.extensions.rri.organisation_members import ORGANISATION_MEMBERS
from registry_adapter.rri.extensions.rri.release_members import RELEASE_MEMBERS
from registry_adapter.rri.extensions.rri.rri_gateways_factory import gateways

# The hooks of the extension, by target (`RriExtensionPart.members`).
MEMBERS = {"domainName": DOMAIN_MEMBERS, "organisation": ORGANISATION_MEMBERS, "releaseProcess": RELEASE_MEMBERS}

__all__ = ["MEMBERS", "gateways"]
