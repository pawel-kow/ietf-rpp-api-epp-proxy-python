"""The OpenAPI fragment of the delegation check extension: the path of the Process Object it adds to a domain name
(docs/extensions/delegation-check-extension.md), made by `rpp.schema.process_openapi`."""
from rpp.schema.process_openapi import ProcessPaths, process_paths

HANDLERS = "extensions.delegation_check.rpp.handlers"

PROCESSES = (
    ProcessPaths("delegationCheckProcess", "domainNameDelegationCheckProcesses",
                 f"{HANDLERS}.delegation_check_process_handlers"),
)


def openapi_fragment(drafts: dict) -> dict:
    """The paths and the schemas the extension adds to the OpenAPI document `drafts`, which it reads and does not change."""
    schemas: dict = {}
    return {"paths": process_paths(drafts, schemas, PROCESSES), "components": {"schemas": schemas}}
