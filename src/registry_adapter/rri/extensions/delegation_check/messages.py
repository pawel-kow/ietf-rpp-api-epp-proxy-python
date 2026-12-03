"""The notifications of the registry (QUEUE-READ) that the delegation check extension has a message type for: `expireWarning` and
`expire`, as the event of the extension's core (docs/extensions/delegation-check-extension.md). The domain is referred to by its
A-label (`msg:ace`) and the date is its `msg:expire`."""
from core.model.message.extension_event import ExtensionEvent
from extensions.delegation_check.core.extension_id import EXTENSION_ID
from extensions.delegation_check.core.model.delegation_check_message_event import (
    DelegationCheckMessageKind, DomainExpiryMessageEvent,
)
from registry_adapter.rri.commands.shared.rri_time import utc_time
from registry_adapter.rri.extensions.messages.references import domain_reference
from registry_adapter.rri.message_type import RriMessageType
from registry_adapter.rri.xml.generated.message_5_0 import MsgTypeType


def _expiry(kind: DelegationCheckMessageKind, element) -> ExtensionEvent:
    return ExtensionEvent(extension_id=EXTENSION_ID, event=DomainExpiryMessageEvent(
        kind=kind, objects=tuple(domain_reference(domain, utc_time(domain.expire)) for domain in element.domain)))


MESSAGE_TYPES = (
    RriMessageType(msg_type=MsgTypeType.EXPIRE_WARNING, identifier=DelegationCheckMessageKind.EXPIRY_WARNING.value,
                   translate=lambda m: _expiry(DelegationCheckMessageKind.EXPIRY_WARNING, m.expire_warning)),
    RriMessageType(msg_type=MsgTypeType.EXPIRE, identifier=DelegationCheckMessageKind.EXPIRY.value,
                   translate=lambda m: _expiry(DelegationCheckMessageKind.EXPIRY, m.expire)),
)
