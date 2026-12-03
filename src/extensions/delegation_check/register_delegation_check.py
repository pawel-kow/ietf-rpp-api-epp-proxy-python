import json
from pathlib import Path

from extensions.delegation_check.core.extension_id import EXTENSION_ID
from extensions.delegation_check.rpp.mapping.messages import DelegationCheckMessageMapper
from extensions.delegation_check.rpp.schema.openapi_fragment import HANDLERS, openapi_fragment
from registration import ExtensionRegistry, RegisteredExtension
from rpp.mapping.message.message_mappers import MESSAGE_MAPPERS

SCHEMAS = Path(__file__).parent / "rpp" / "schema"

# The Process Object it adds to a domain name (docs/extensions/delegation-check-extension.md).
PROCESSES = {"domainName": ("delegationCheckProcess",)}

# Its operations, the leaf the test selectors read.
DELEGATION_CHECK_PROCESS = "domainName.processes.delegationCheckProcess.operations"


def register(registry: ExtensionRegistry) -> None:
    """Registers the extension (docs/extensions/delegation-check-extension.md): its schema, the path and handlers of its Process
    Object, the mapper of its message types, and the leaf it adds to the backend profile. It has no object of its own and depends on
    the messages extension."""
    MESSAGE_MAPPERS.add(DelegationCheckMessageMapper())
    registry.add(RegisteredExtension(
        id=EXTENSION_ID,
        schema=json.loads((SCHEMAS / "delegation-check-extension.schema.json").read_text(encoding="utf-8")),
        data_objects={},
        objects=(),
        processes=PROCESSES,
        openapi=openapi_fragment,
        handlers=HANDLERS,
        profile_layer={
            "extensions": [EXTENSION_ID],
            "domainName": {"processes": {"delegationCheckProcess": {"operations": ["create", "read"]}}},
        },
        profile_leaves={DELEGATION_CHECK_PROCESS: tuple},
    ))
