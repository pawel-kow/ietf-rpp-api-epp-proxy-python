"""The Authorisation Information Direct-to-Registrant Process Object of the authinfo extension (docs/extensions/authinfo-extension.md)."""
from extensions.authinfo.rpp.dto.rpp_auth_info_direct_to_registrant_process import RPPAuthInfoDirectToRegistrantProcess
from rpp.schema.validator import validate_request_schema, validate_schema


def check_request(rpp: dict, extensions: tuple[str, ...] = ()) -> None:
    """Validates a create request, which holds nothing but its type."""
    validate_request_schema("authInfoDirectToRegistrantProcess.create", rpp, extensions)


def model_to_rpp(extensions: tuple[str, ...] = ()) -> dict:
    """The response of a create: the process, which has no data element."""
    process_dict = RPPAuthInfoDirectToRegistrantProcess().to_rpp()
    validate_schema("authInfoDirectToRegistrantProcess.read", process_dict, extensions)
    return process_dict
