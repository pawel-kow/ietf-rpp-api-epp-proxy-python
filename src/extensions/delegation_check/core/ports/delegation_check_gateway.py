from typing import Protocol

from core.result.error_response import ErrorResponse
from core.result.operation_response import OperationResponse
from extensions.delegation_check.core.model.delegation_check import DelegationCheck


class DelegationCheckGateway(Protocol):
    """The delegation check of a domain name that the server runs and holds the domain name for."""

    def info(self, name: str, client_transaction_id=None) -> OperationResponse[DelegationCheck] | ErrorResponse:
        """The domain `name` with its delegation: whether it failed, and its deletion deadline."""

    def repeat(self, check: DelegationCheck, client_transaction_id=None) -> OperationResponse[None] | ErrorResponse:
        """Has the server check the delegation again, with the data of the domain of `check` (what `info` returned). An answer
        of success means the check passed; a refused one that it failed, with the domain unchanged."""
