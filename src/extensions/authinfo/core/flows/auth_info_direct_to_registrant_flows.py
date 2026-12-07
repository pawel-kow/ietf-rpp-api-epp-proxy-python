from core.ports.registry_backend import RegistryBackend
from core.result.error_response import ErrorResponse
from core.result.operation_response import OperationResponse
from extensions.authinfo.core.flows.auth_info_process_flows import sponsor_only_existing
from extensions.authinfo.core.model.auth_info_process import AuthInfoProcess
from extensions.authinfo.core.ports.authinfo_gateways import EXTENSION_ID, AuthInfoGateways


def create_auth_info_direct_to_registrant(backend: RegistryBackend, name: str,
                                          client_transaction_id) -> OperationResponse[None] | ErrorResponse:
    """Asks the registry to issue authorisation information for the domain name, for any authenticated client."""
    gateways: AuthInfoGateways = backend.extension(EXTENSION_ID)
    return gateways.auth_info_direct_to_registrants.create(name, client_transaction_id=client_transaction_id)


def read_auth_info_direct_to_registrant(backend: RegistryBackend, name: str,
                                        client_transaction_id) -> OperationResponse[AuthInfoProcess] | ErrorResponse:
    """The expiry date of the issued authorisation information. Only the sponsor may read it, and a domain without it
    has no such process."""
    gateways: AuthInfoGateways = backend.extension(EXTENSION_ID)
    info = gateways.auth_info_direct_to_registrants.info(name, client_transaction_id=client_transaction_id)
    return sponsor_only_existing(backend, info, client_transaction_id)
