from registry_adapter.rri.commands.domain.common import domain_names, DomainState
from registry_adapter.rri.commands.shared.rri_command import run
from registry_adapter.rri.xml.generated.domain_5_0 import Chholder, Chprov, Update


def rri_domain_update(client, name: str, state: DomainState, client_transaction_id=None, n=1, codes: dict | None = None,
                    payload_of=None):
    """UPDATE: the full state. What is left out is deleted. `codes` map the DENIC codes whose meaning the caller knows."""
    return run(client, client_transaction_id, write=True, n=n, codes=codes, payload_of=payload_of,
               registry_denic_de_domain_5_0_update=Update(**domain_names(name), **state.fields(name)))


def rri_domain_chholder(client, name: str, state: DomainState, client_transaction_id=None, n=1):
    """CHHOLDER: the full state with new holders. It removes every AuthInfo of the domain."""
    return run(client, client_transaction_id, write=True, n=n,
               chholder=Chholder(**domain_names(name), **state.fields(name)))


def rri_domain_chprov(client, name: str, state: DomainState, auth_info: str, client_transaction_id=None):
    """CHPROV: the full state with the gainer's contacts, and the AuthInfo1 or AuthInfo2 in plaintext, so it is not
    printed. It moves the domain to the requester at once."""
    return run(client, client_transaction_id, write=True, loggable=False,
               chprov=Chprov(**domain_names(name), **state.fields(name), auth_info=auth_info))
