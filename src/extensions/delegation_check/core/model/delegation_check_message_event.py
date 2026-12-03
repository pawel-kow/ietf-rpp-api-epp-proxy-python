from dataclasses import dataclass
from enum import Enum

from extensions.messages.core.model.object_reference import ObjectReference


class DelegationCheckMessageKind(Enum):
    """The notifications about domain names with a failed delegation, by the identifier of the message type they are read as."""
    EXPIRY_WARNING = "domainExpiryWarningMessage"
    EXPIRY = "domainExpiryMessage"


@dataclass(kw_only=True)
class DomainExpiryMessageEvent:
    """Domain names with a failed delegation that will be deleted or were deleted, each with the date of its deletion."""
    kind: DelegationCheckMessageKind
    objects: tuple[ObjectReference, ...]
