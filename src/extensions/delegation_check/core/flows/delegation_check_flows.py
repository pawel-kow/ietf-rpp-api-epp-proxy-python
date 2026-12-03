from core.ports.registry_backend import RegistryBackend
from core.result.error_response import ErrorResponse
from core.result.operation_response import OperationResponse
from core.result.result_code import ResultCode
from extensions.delegation_check.core.model.delegation_check import DelegationCheck
from extensions.delegation_check.core.model.delegation_check_process import (
    FAILED, PASSED, DelegationCheckProcess,
)
from extensions.delegation_check.core.ports.delegation_check_gateways import EXTENSION_ID, DelegationCheckGateways


def _error(code: ResultCode, msg: str, info: OperationResponse, client_transaction_id) -> ErrorResponse:
    return ErrorResponse(code=code, msg=msg, server_transaction_id=info.server_transaction_id,
                         client_transaction_id=client_transaction_id)


def _read(backend: RegistryBackend, name: str, client_transaction_id) -> OperationResponse[DelegationCheck] | ErrorResponse:
    """The domain with its delegation, for the sponsor only: another client is refused whatever the state of the domain."""
    gateways: DelegationCheckGateways = backend.extension(EXTENSION_ID)
    info = gateways.delegation_checks.info(name, client_transaction_id=client_transaction_id)
    if isinstance(info, ErrorResponse):
        return info
    check: DelegationCheck = info.payload
    # A domain without a named sponsor that is not failed is answered by its state; a failed one cannot be verified.
    if check.sponsor_id is None and not check.failed:
        return info
    if check.sponsor_id is None or check.sponsor_id.lower() != backend.sponsor_id.lower():
        return _error(ResultCode.AUTHORIZATION_ERROR, "Only the sponsoring client can use the delegation check of the domain name",
                      info, client_transaction_id)
    return info


def read_delegation_check(backend: RegistryBackend, name: str,
                          client_transaction_id) -> OperationResponse[DelegationCheckProcess] | ErrorResponse:
    """The delegation check of a domain name with a failed delegation: the result `failed` and the deletion deadline."""
    info = _read(backend, name, client_transaction_id)
    if isinstance(info, ErrorResponse):
        return info
    check: DelegationCheck = info.payload
    if not check.failed:
        return _error(ResultCode.OBJECT_DOES_NOT_EXIST, "The domain name has no failed delegation", info, client_transaction_id)
    return OperationResponse(code=info.code, msg=info.msg, server_transaction_id=info.server_transaction_id,
                             client_transaction_id=client_transaction_id,
                             payload=DelegationCheckProcess(result=FAILED, deletion_deadline=check.deletion_deadline))


def repeat_delegation_check(backend: RegistryBackend, name: str,
                            client_transaction_id) -> OperationResponse[DelegationCheckProcess] | ErrorResponse:
    """Repeats the delegation check of a domain name with a failed delegation. A domain without one has nothing sent after the
    read of it. A check that fails is the refusal of the gateway, with the domain unchanged."""
    info = _read(backend, name, client_transaction_id)
    if isinstance(info, ErrorResponse):
        return info
    check: DelegationCheck = info.payload
    if not check.failed:
        return _error(ResultCode.OBJECT_STATUS_PROHIBITS_OPERATION, "The domain name has no failed delegation to check again",
                      info, client_transaction_id)
    gateways: DelegationCheckGateways = backend.extension(EXTENSION_ID)
    repeated = gateways.delegation_checks.repeat(check, client_transaction_id=client_transaction_id)
    if isinstance(repeated, ErrorResponse):
        return repeated
    return OperationResponse(code=repeated.code, msg=repeated.msg, server_transaction_id=repeated.server_transaction_id,
                             client_transaction_id=client_transaction_id, payload=DelegationCheckProcess(result=PASSED))
