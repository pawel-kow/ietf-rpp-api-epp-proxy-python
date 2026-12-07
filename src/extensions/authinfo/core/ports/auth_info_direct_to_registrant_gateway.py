from typing import Protocol

from core.result.error_response import ErrorResponse
from core.result.operation_response import OperationResponse
from extensions.authinfo.core.model.auth_info_process import AuthInfoProcess


class AuthInfoDirectToRegistrantGateway(Protocol):
    """The registry issues authorisation information for a domain name and delivers it to its registrants. `info` answers
    an `AuthInfoProcess` for the issued authorisation information, with `exists` False for a domain that has none."""

    def create(self, name: str, client_transaction_id=None) -> OperationResponse[None] | ErrorResponse: ...

    def info(self, name: str, client_transaction_id=None) -> OperationResponse[AuthInfoProcess] | ErrorResponse: ...
