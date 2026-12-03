from extensions.delegation_check.core.ports.delegation_check_gateways import DelegationCheckGateways
from registry_adapter.rri.extensions.delegation_check.rri_delegation_check_gateway import RriDelegationCheckGateway
from registry_adapter.rri.session.rri_client import RriClient


def gateways(client: RriClient, parts=()) -> DelegationCheckGateways:
    """The gateways of the delegation check extension over one RRI session (`RriBackend.extension`)."""
    return DelegationCheckGateways(delegation_checks=RriDelegationCheckGateway(client, parts))
