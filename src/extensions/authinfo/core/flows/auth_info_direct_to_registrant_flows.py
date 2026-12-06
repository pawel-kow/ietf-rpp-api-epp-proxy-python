from core.ports.registry_backend import RegistryBackend
from core.result.error_response import ErrorResponse
from core.result.operation_response import OperationResponse
from core.result.result_code import ResultCode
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
    if isinstance(info, ErrorResponse):
        return info
    if (info.payload.sponsor_id or "").lower() != backend.sponsor_id.lower():
        return ErrorResponse(code=ResultCode.AUTHORIZATION_ERROR,
                             msg="Only the sponsoring client can read the authorisation information",
                             server_transaction_id=info.server_transaction_id,
                             client_transaction_id=client_transaction_id)
    if not info.payload.exists:
        return ErrorResponse(code=ResultCode.OBJECT_DOES_NOT_EXIST, msg="The domain name has no authorisation information",
                             server_transaction_id=info.server_transaction_id,
                             client_transaction_id=client_transaction_id)
    return info
