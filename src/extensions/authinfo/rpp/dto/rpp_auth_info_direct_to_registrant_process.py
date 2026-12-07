from dataclasses import dataclass
from typing import Optional

from dataclasses_json import dataclass_json, Undefined

from rpp.dto.rpp_object import RPPObject, type_field


@dataclass_json(undefined=Undefined.RAISE)
@dataclass(kw_only=True)
class RPPAuthInfoDirectToRegistrantProcess(RPPObject):
    """The Authorisation Information Direct-to-Registrant Process Object of the authinfo extension: its only data element is the read-only Expiry Date."""
    at_type: str = type_field("authInfoDirectToRegistrantProcess")
    expiryDate: Optional[str] = None
