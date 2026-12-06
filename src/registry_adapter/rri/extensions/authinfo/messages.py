"""The notifications of the registry (QUEUE-READ) that the authinfo extension has a message type for: `authInfoExpire`,
`authInfo2Notify` and `authInfo2Delete`, as the event of the extension's core (docs/extensions/authinfo-extension.md)."""
from core.model.message.extension_event import ExtensionEvent
from extensions.authinfo.core.extension_id import EXTENSION_ID
from extensions.authinfo.core.model.auth_info_message_event import AuthInfoMessageEvent
from extensions.authinfo.core.model.auth_info_message_kind import AuthInfoMessageKind
from registry_adapter.rri.commands.shared.rri_time import utc_time
from registry_adapter.rri.extensions.messages.references import domain_reference, registry_notices
from registry_adapter.rri.message_type import RriMessageType
from registry_adapter.rri.xml.generated.message_5_0 import Message, MsgTypeType


def _expired(message: Message):
    element = message.auth_info_expire
    return ExtensionEvent(extension_id=EXTENSION_ID, event=AuthInfoMessageEvent(
        kind=AuthInfoMessageKind.EXPIRED, object=domain_reference(element.domain), expiry_date=utc_time(element.authinfoexpire)))


def _direct_to_registrant(message: Message):
    return ExtensionEvent(extension_id=EXTENSION_ID, event=AuthInfoMessageEvent(
        kind=AuthInfoMessageKind.DIRECT_TO_REGISTRANT, object=domain_reference(message.auth_info2_notify.domain)))


def _withdrawn(message: Message):
    element = message.auth_info2_delete
    return ExtensionEvent(extension_id=EXTENSION_ID, event=AuthInfoMessageEvent(
        kind=AuthInfoMessageKind.WITHDRAWN, object=domain_reference(element.domain), notices=registry_notices(element.message)))


MESSAGE_TYPES = (
    RriMessageType(msg_type=MsgTypeType.AUTH_INFO_EXPIRE, identifier=AuthInfoMessageKind.EXPIRED.value, translate=_expired),
    RriMessageType(msg_type=MsgTypeType.AUTH_INFO2_NOTIFY, identifier=AuthInfoMessageKind.DIRECT_TO_REGISTRANT.value, translate=_direct_to_registrant),
    RriMessageType(msg_type=MsgTypeType.AUTH_INFO2_DELETE, identifier=AuthInfoMessageKind.WITHDRAWN.value, translate=_withdrawn),
)
