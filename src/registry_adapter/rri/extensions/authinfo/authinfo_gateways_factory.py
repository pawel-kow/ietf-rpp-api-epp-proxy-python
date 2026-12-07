from extensions.authinfo.core.ports.authinfo_gateways import AuthInfoGateways
from registry_adapter.rri.extensions.authinfo.rri_auth_info_direct_to_registrant_gateway import RriAuthInfoDirectToRegistrantGateway
from registry_adapter.rri.extensions.authinfo.rri_auth_info_process_gateway import RriAuthInfoProcessGateway
from registry_adapter.rri.session.rri_client import RriClient


def gateways(client: RriClient, parts=()) -> AuthInfoGateways:
    """The gateways of the authinfo extension over one RRI session (`RriBackend.extension`)."""
    return AuthInfoGateways(auth_info_processes=RriAuthInfoProcessGateway(client),
                            auth_info_direct_to_registrants=RriAuthInfoDirectToRegistrantGateway(client))
