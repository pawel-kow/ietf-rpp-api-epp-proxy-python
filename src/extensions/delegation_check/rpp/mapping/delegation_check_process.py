"""The Delegation Check Process Object of the delegation check extension (docs/extensions/delegation-check-extension.md): a Create has no
data element, and the response of both operations is the process."""
from extensions.delegation_check.core.model.delegation_check_process import DelegationCheckProcess
from extensions.delegation_check.rpp.dto.rpp_delegation_check_process import (
    RPPDelegationCheckProcess, RPPDelegationCheckProcessCreate,
)
from rpp.mapping.shared.common import parse_rpp
from rpp.schema.validator import validate_request_schema, validate_schema


def check_create(rpp: dict, extensions: tuple[str, ...] = ()) -> None:
    """Validates a create request: it names the type and nothing else."""
    validate_request_schema("delegationCheckProcess.create", rpp, extensions)
    parse_rpp(RPPDelegationCheckProcessCreate, rpp)


def model_to_rpp(process: DelegationCheckProcess, extensions: tuple[str, ...] = ()) -> dict:
    """The response of a read or a create."""
    rpp = RPPDelegationCheckProcess(result=process.result, deletionDeadline=process.deletion_deadline).to_rpp()
    validate_schema("delegationCheckProcess.read", rpp, extensions)
    return rpp
