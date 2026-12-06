from core.ports.registry_backend import RegistryBackend
from core.result.error_response import ErrorResponse
from core.result.operation_response import OperationResponse
from extensions.authinfo.core.ports.authinfo_gateways import EXTENSION_ID, AuthInfoGateways


def create_auth_info_direct_to_registrant(backend: RegistryBackend, name: str,
                           client_transaction_id) -> OperationResponse[None] | ErrorResponse:
    """Asks the registry to issue authorisation information for the domain name, for any authenticated client."""
    gateways: AuthInfoGateways = backend.extension(EXTENSION_ID)
    return gateways.auth_info_direct_to_registrants.create(name, client_transaction_id=client_transaction_id)
