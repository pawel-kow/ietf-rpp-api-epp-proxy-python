"""The message types of the delegation check extension (docs/extensions/delegation-check-extension.md): the event of its core as the
`data` of a message, for the definitions `rpp:messages` of its schema maps."""
from extensions.delegation_check.core.extension_id import EXTENSION_ID
from extensions.delegation_check.core.model.delegation_check_message_event import DomainExpiryMessageEvent
from extensions.messages.rpp.mapping.components import reference


class DelegationCheckMessageMapper:
    """Maps the event of the delegation check extension to the data of its message types."""
    extension_id = EXTENSION_ID

    def to_rpp(self, event) -> dict:
        if not isinstance(event, DomainExpiryMessageEvent):
            raise ValueError(f"No message type of the delegation check extension for {type(event).__name__}")
        return {"@type": event.kind.value, "objects": [reference(r) for r in event.objects]}
