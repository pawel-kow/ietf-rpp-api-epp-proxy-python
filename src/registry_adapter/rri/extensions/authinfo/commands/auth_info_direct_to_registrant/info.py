from extensions.authinfo.core.model.auth_info_process import AuthInfoProcess
from registry_adapter.rri.commands.domain.common import domain_names
from registry_adapter.rri.commands.shared.rri_command import data_of, run
from registry_adapter.rri.extensions.authinfo.expiry import auth_info_of
from registry_adapter.rri.xml.generated.domain_5_0 import Info, InfoData


def auth_info_direct_to_registrant_from_rri(data: InfoData) -> AuthInfoProcess:
    """The AuthInfo2 of a domain and its sponsor."""
    return auth_info_of(data, data.auth_info2, "authInfo2")


def rri_auth_info_direct_to_registrant_info(client, name: str, client_transaction_id=None):
    """Domain INFO, for the expiry date of the AuthInfo2."""
    return run(client, client_transaction_id, write=False,
               payload_of=lambda transaction: auth_info_direct_to_registrant_from_rri(data_of(transaction, InfoData)),
               info_1=Info(**domain_names(name), recursive=False))
