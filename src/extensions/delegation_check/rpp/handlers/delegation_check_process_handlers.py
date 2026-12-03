"""The Delegation Check Process Object of the delegation check extension (docs/extensions/delegation-check-extension.md): the Read at
`latest` and the Create, which has no process resource (200 without a Location). The other operations have no handler (501)."""
from core.result.error_response import ErrorResponse
from extensions.delegation_check.core.flows.delegation_check_flows import read_delegation_check, repeat_delegation_check
from extensions.delegation_check.rpp.mapping import delegation_check_process
from rpp.http.context import get_backend, request_profile, response_profile
from rpp.http.headers import client_transaction_id, generate_rpp_response_headers
from rpp.http.operation import map_request, rpp_operation
from rpp.http.problem import raise_registry_error


@rpp_operation
def domainNameDelegationCheckProcesses_read(name):
    response = read_delegation_check(get_backend(), name, client_transaction_id())
    if isinstance(response, ErrorResponse):
        raise_registry_error(response)
    return (delegation_check_process.model_to_rpp(response.payload, response_profile().extensions), 200,
            generate_rpp_response_headers(response))


@rpp_operation
def domainNameDelegationCheckProcesses_create(name, body):
    map_request(delegation_check_process.check_create, body, request_profile().extensions)
    response = repeat_delegation_check(get_backend(), name, client_transaction_id())
    if isinstance(response, ErrorResponse):
        raise_registry_error(response)
    return (delegation_check_process.model_to_rpp(response.payload, request_profile().extensions), 200,
            generate_rpp_response_headers(response))
