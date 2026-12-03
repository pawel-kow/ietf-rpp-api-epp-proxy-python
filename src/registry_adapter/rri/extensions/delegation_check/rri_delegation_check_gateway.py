from extensions.delegation_check.core.model.delegation_check import DelegationCheck
from registry_adapter.rri.extensions.delegation_check.commands.delegation_check.info import rri_delegation_check_info
from registry_adapter.rri.extensions.delegation_check.commands.delegation_check.repeat import rri_delegation_check_repeat
from registry_adapter.rri.member_hooks import MemberHooks


class RriDelegationCheckGateway:
    """The delegation check of a domain name: a domain INFO, and an UPDATE with its data, on which the registry runs the
    predelegation check."""

    def __init__(self, client, parts=()):
        self.client = client
        # What the extensions add to the domain commands (`MEMBERS["domainName"]`): the UPDATE states them as the INFO read them.
        self._members = MemberHooks(parts, "domainName")

    def info(self, name: str, client_transaction_id=None):
        return rri_delegation_check_info(self.client, name, self._members, client_transaction_id)

    def repeat(self, check: DelegationCheck, client_transaction_id=None):
        return rri_delegation_check_repeat(self.client, check, self._members, client_transaction_id)
