from dataclasses import dataclass

from extensions.authinfo.core.extension_id import EXTENSION_ID
from extensions.authinfo.core.ports.auth_info_direct_to_registrant_gateway import AuthInfoDirectToRegistrantGateway
from extensions.authinfo.core.ports.auth_info_process_gateway import AuthInfoProcessGateway

__all__ = ["EXTENSION_ID", "AuthInfoGateways"]


@dataclass(frozen=True)
class AuthInfoGateways:
    """What a backend that holds the authinfo extension gives for it (`RegistryBackend.extension(EXTENSION_ID)`)."""
    auth_info_processes: AuthInfoProcessGateway
    auth_info_direct_to_registrants: AuthInfoDirectToRegistrantGateway
