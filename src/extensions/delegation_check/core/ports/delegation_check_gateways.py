from dataclasses import dataclass

from extensions.delegation_check.core.extension_id import EXTENSION_ID
from extensions.delegation_check.core.ports.delegation_check_gateway import DelegationCheckGateway

__all__ = ["EXTENSION_ID", "DelegationCheckGateways"]


@dataclass(frozen=True)
class DelegationCheckGateways:
    """What a backend that holds the delegation check extension gives for it (`RegistryBackend.extension(EXTENSION_ID)`)."""
    delegation_checks: DelegationCheckGateway
