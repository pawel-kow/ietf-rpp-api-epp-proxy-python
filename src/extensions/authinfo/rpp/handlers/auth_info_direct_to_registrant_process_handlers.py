"""The Authorisation Information Direct-to-Registrant Process Object of the authinfo extension (docs/extensions/authinfo-extension.md)."""
from core.result.error_response import ErrorResponse
from extensions.authinfo.core.flows.auth_info_direct_to_registrant_flows import (
    create_auth_info_direct_to_registrant, read_auth_info_direct_to_registrant,
)
from extensions.authinfo.rpp.mapping import auth_info_direct_to_registrant_process
from rpp.http.context import get_backend, request_profile
from rpp.http.headers import client_transaction_id, generate_rpp_response_headers
from rpp.http.operation import map_request, rpp_operation
from rpp.http.problem import raise_registry_error


@rpp_operation
def domainNameAuthInfoDirectToRegistrantProcesses_create(name, body):
    map_request(auth_info_direct_to_registrant_process.check_request, body, request_profile().extensions)
    response = create_auth_info_direct_to_registrant(get_backend(), name, client_transaction_id())
    if isinstance(response, ErrorResponse):
        raise_registry_error(response)
    return (auth_info_direct_to_registrant_process.model_to_rpp(extensions=request_profile().extensions), 200,
            generate_rpp_response_headers(response))


@rpp_operation
def domainNameAuthInfoDirectToRegistrantProcesses_read(name):
    response = read_auth_info_direct_to_registrant(get_backend(), name, client_transaction_id())
    if isinstance(response, ErrorResponse):
        raise_registry_error(response)
    return (auth_info_direct_to_registrant_process.model_to_rpp(response.payload, request_profile().extensions), 200,
            generate_rpp_response_headers(response))
