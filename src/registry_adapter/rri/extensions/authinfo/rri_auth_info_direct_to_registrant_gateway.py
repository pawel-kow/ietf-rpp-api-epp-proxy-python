from registry_adapter.rri.extensions.authinfo.commands.auth_info_direct_to_registrant.create import rri_auth_info_direct_to_registrant_create


class RriAuthInfoDirectToRegistrantGateway:
    """The AuthInfo2 of a domain: CREATE-AUTHINFO2."""

    def __init__(self, client):
        self.client = client

    def create(self, name, client_transaction_id=None):
        return rri_auth_info_direct_to_registrant_create(self.client, name, client_transaction_id)
