import json
from pathlib import Path

from extensions.authinfo.core.extension_id import EXTENSION_ID
from extensions.authinfo.rpp.mapping.messages import AuthInfoMessageMapper
from extensions.authinfo.rpp.schema.openapi_fragment import HANDLERS, openapi_fragment
from registration import ExtensionRegistry, RegisteredExtension
from rpp.mapping.message.message_mappers import MESSAGE_MAPPERS

SCHEMAS = Path(__file__).parent / "rpp" / "schema"

# The Process Objects it adds to a domain name (docs/extensions/authinfo-extension.md).
PROCESSES = {"domainName": ("authInfoProcess", "authInfoDirectToRegistrantProcess")}

# The operations of each, the leaves the test selectors read.
AUTH_INFO_PROCESS = "domainName.processes.authInfoProcess.operations"

AUTH_INFO_DIRECT_TO_REGISTRANT_PROCESS = "domainName.processes.authInfoDirectToRegistrantProcess.operations"


def register(registry: ExtensionRegistry) -> None:
    """Registers the extension (docs/extensions/authinfo-extension.md): its schema, the paths and handlers of its two Process
    Objects, the mapper of its message types, and the leaves it adds to the backend profile. It
    has no object of its own and depends on the messages extension."""
    MESSAGE_MAPPERS.add(AuthInfoMessageMapper())
    registry.add(RegisteredExtension(
        id=EXTENSION_ID,
        schema=json.loads((SCHEMAS / "authinfo-extension.schema.json").read_text(encoding="utf-8")),
        data_objects={},
        objects=(),
        processes=PROCESSES,
        openapi=openapi_fragment,
        handlers=HANDLERS,
        profile_layer={
            "extensions": [EXTENSION_ID],
            "domainName": {"processes": {"authInfoProcess": {"operations": ["create", "read", "delete"]},
                                         "authInfoDirectToRegistrantProcess": {"operations": ["create", "read"]}}},
        },
        profile_leaves={AUTH_INFO_PROCESS: tuple, AUTH_INFO_DIRECT_TO_REGISTRANT_PROCESS: tuple},
    ))
