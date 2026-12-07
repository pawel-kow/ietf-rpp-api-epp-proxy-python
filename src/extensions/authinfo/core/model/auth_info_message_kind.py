from enum import Enum


class AuthInfoMessageKind(Enum):
    """What the registry notifies about the authorisation information of a domain name, with the identifier of the message type
    that reports it."""
    EXPIRED = "authInfoExpiryMessage"
    DIRECT_TO_REGISTRANT = "authInfoDirectToRegistrantMessage"
    WITHDRAWN = "authInfoWithdrawalMessage"
