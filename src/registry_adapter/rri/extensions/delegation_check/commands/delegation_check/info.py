from extensions.delegation_check.core.model.delegation_check import DelegationCheck
from registry_adapter.rri.commands.domain.common import domain_from_rri, domain_names
from registry_adapter.rri.commands.shared.rri_command import data_of, run
from registry_adapter.rri.commands.shared.rri_time import utc_time
from registry_adapter.rri.member_hooks import MemberHooks
from registry_adapter.rri.xml.generated.domain_5_0 import Info, InfoData, StatusType


def delegation_check_from_rri(data: InfoData, members: MemberHooks) -> DelegationCheck:
    """The domain of an INFO, with its delegation: failed in the registry's status `failed`, with `expire` as the deadline."""
    return DelegationCheck(
        domain=domain_from_rri(data, None, members),
        sponsor_id=data.reg_acc.reg_acc_id if data.reg_acc else None,
        failed=data.status == StatusType.FAILED,
        deletion_deadline=utc_time(data.expire) if data.status == StatusType.FAILED and data.expire else None)


def rri_delegation_check_info(client, name: str, members: MemberHooks, client_transaction_id=None):
    """Domain INFO, not recursive, as the domain gateway sends it."""
    return run(client, client_transaction_id, write=False,
               payload_of=lambda transaction: delegation_check_from_rri(data_of(transaction, InfoData), members),
               info_1=Info(**domain_names(name), recursive=False))
