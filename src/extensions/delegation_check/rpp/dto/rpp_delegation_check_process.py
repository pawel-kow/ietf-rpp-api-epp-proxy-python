from dataclasses import dataclass
from typing import Optional

from dataclasses_json import dataclass_json, Undefined

from rpp.dto.rpp_object import RPPObject, type_field


@dataclass_json(undefined=Undefined.RAISE)
@dataclass(kw_only=True)
class RPPDelegationCheckProcess(RPPObject):
    """The Delegation Check Process Object of the delegation check extension (docs/extensions/delegation-check-extension.md)."""
    at_type: str = type_field("delegationCheckProcess")
    result: str
    deletionDeadline: Optional[str] = None


@dataclass_json(undefined=Undefined.RAISE)
@dataclass(kw_only=True)
class RPPDelegationCheckProcessCreate(RPPObject):
    """The request of a Create: it has no data element of its own."""
    at_type: str = type_field("delegationCheckProcess")
