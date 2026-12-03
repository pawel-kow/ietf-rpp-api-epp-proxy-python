from core.capabilities.unsupported_feature import UnsupportedFeature
from core.result.error_response import ErrorResponse
from core.result.operation_response import OperationResponse
from core.result.result_code import ResultCode
from extensions.delegation_check.core.model.delegation_check import DelegationCheck
from registry_adapter.rri.commands.domain.common import no_dns_data, state_of_domain
from registry_adapter.rri.commands.domain.update import rri_domain_update
from registry_adapter.rri.commands.shared.rri_command import refused
from registry_adapter.rri.member_hooks import MemberHooks

# The registry refuses the UPDATE of a domain whose DNS data fail its predelegation check with one of these codes (MTEST:
# 53300102912, domain_update/test48): class 5 codes, which would be a 500 without this mapping. 53300100021 (a technical problem
# of the check, retry later) is not mapped.
PREDELEGATION_CODES = ("53300102902", "53300102912", "56300108812", "63300102913")

CODES = {code: ResultCode.PARAMETER_VALUE_POLICY_ERROR for code in PREDELEGATION_CODES}

# MTEST accepts the UPDATE of a domain that is `failed` whose check fails again (2026-12-02): the result is `success`, the domain
# stays `failed` with its deadline, and the reply names the check: a warning 33300102900 ("Domain Status is failed", with the
# deadline) and the predelegation codes as warnings. So a reply with one of these codes is a check that failed.
STATUS_FAILED_CODE = "33300102900"


def _codes(transaction) -> frozenset:
    """The codes of the messages of a reply."""
    return frozenset(str(message.code) for message in transaction.message if message.code is not None)


def rri_delegation_check_repeat(client, check: DelegationCheck, members: MemberHooks, client_transaction_id=None):
    """UPDATE with the data the INFO read, which the registry replaces by itself (an UPDATE changes nothing it states again), and
    on which it runs the predelegation check. Two commands with the INFO, not atomic."""
    name = check.domain.name
    try:
        state = state_of_domain(check.domain, members)
    except UnsupportedFeature as e:      # what an extension cannot state in a command of RRI
        return refused(e.code, str(e), client_transaction_id)
    if not state.dnsentries(name):
        return no_dns_data(client_transaction_id)
    updated = rri_domain_update(client, name, state, client_transaction_id, codes=CODES, payload_of=_codes)
    if isinstance(updated, ErrorResponse):
        return updated
    failed = updated.payload & {STATUS_FAILED_CODE, *PREDELEGATION_CODES}
    if failed:
        return ErrorResponse(code=ResultCode.PARAMETER_VALUE_POLICY_ERROR, msg="The delegation check failed",
                             server_transaction_id=updated.server_transaction_id, client_transaction_id=client_transaction_id,
                             registry_code=min(failed & set(PREDELEGATION_CODES), default=STATUS_FAILED_CODE))
    return OperationResponse(code=updated.code, msg=updated.msg, server_transaction_id=updated.server_transaction_id,
                             client_transaction_id=client_transaction_id)
