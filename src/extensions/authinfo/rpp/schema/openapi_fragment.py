"""The OpenAPI fragment of the authinfo extension: the paths of the two Process Objects it adds to a domain name
(docs/extensions/authinfo-extension.md), made by `rpp.schema.process_openapi`."""
from rpp.schema.process_openapi import ProcessPaths, process_paths

HANDLERS = "extensions.authinfo.rpp.handlers"

PROCESSES = (
    ProcessPaths("authInfoProcess", "domainNameAuthInfoProcesses", f"{HANDLERS}.auth_info_process_handlers"),
    ProcessPaths("authInfoDirectToRegistrantProcess", "domainNameAuthInfoDirectToRegistrantProcesses", f"{HANDLERS}.auth_info_direct_to_registrant_process_handlers"),
)


def openapi_fragment(drafts: dict) -> dict:
    """The paths and the schemas the extension adds to the OpenAPI document `drafts`, which it reads and does not change."""
    schemas: dict = {}
    return {"paths": process_paths(drafts, schemas, PROCESSES), "components": {"schemas": schemas}}
