import json
from pathlib import Path

import yaml

from extensions.rri.core.ports.rri_gateways import EXTENSION_ID
from extensions.rri.rpp.mapping.keep_nameservers_members import KeepNameserversMembers
from extensions.rri.rpp.mapping.request_contact_members import RequestContactMembers
from extensions.rri.rpp.mapping.request_template_members import RequestTemplateMembers
from extensions.release.rpp.mapping.release_process_members import RELEASE_PROCESS_MEMBERS
from extensions.rri.rpp.schema.openapi_fragment import HANDLERS, openapi_fragment
from registration import ExtensionRegistry, RegisteredExtension
from rpp.mapping.domain.domain_members import DOMAIN_MEMBERS
from rpp.mapping.organisation.organisation_members import ORGANISATION_MEMBERS

SCHEMAS = Path(__file__).parent / "rpp" / "schema"

# The top-level data elements of the objects, with their Visibility (docs/rri/rri-extension.md): a request contact has none
# with onDemand Visibility.
DATA_OBJECTS = {
    "requestContact": {"id": "default", "provMetadata": "default", "uriTemplate": "default"},
}

PRESET_KEY = "rri"

STRICT_PRESET_KEY = "rri-strict"

PROFILE_KEY = "rri"

# The request contacts of a domain, 0 to 1 of each role (rri 5.0 reference §5.2): a domain needs none.
REQUEST_CONTACT_LIMITS = {"min_count": 0, "max_count": 1}


def _definition(name: str) -> dict:
    """A definition file of the extension (`rri-preset.yaml`, `rri-strict-preset.yaml`, `rri-profile.yaml`)."""
    return yaml.safe_load((SCHEMAS / name).read_text(encoding="utf-8"))


def _profile() -> dict:
    """The DENIC RRI profile (docs/rri/rri-profile.md) with its Profile Schema."""
    return {**_definition("rri-profile.yaml"),
            "schema": json.loads((SCHEMAS / "rri-profile.schema.json").read_text(encoding="utf-8"))}


def register(registry: ExtensionRegistry) -> None:
    """Registers every part of the extension in the pipeline: its schema, the data model, the OpenAPI fragment and the
    handlers of its request contact paths, the mapper of the request contacts of a domain, the one of the request templates of an organisation, the member it adds to the release process of the release extension, the
    leaves it adds to the backend profile, and the RPP presets that offer it (the preset `rri`, and `rri-strict` with the DENIC RRI profile applied) with the profile."""
    DOMAIN_MEMBERS.add(RequestContactMembers())
    ORGANISATION_MEMBERS.add(RequestTemplateMembers())
    RELEASE_PROCESS_MEMBERS.add(KeepNameserversMembers())
    registry.add(RegisteredExtension(
        id=EXTENSION_ID,
        schema=json.loads((SCHEMAS / "rri-extension.schema.json").read_text(encoding="utf-8")),
        data_objects=DATA_OBJECTS,
        objects=("requestContact",),
        openapi=openapi_fragment,
        handlers=HANDLERS,
        profile_layer={
            "objects": ["requestContact"],
            "extensions": [EXTENSION_ID],
            "presets": [PRESET_KEY],
            "default_preset": PRESET_KEY,
            "domainName": {"generalRequest": REQUEST_CONTACT_LIMITS, "abuse": REQUEST_CONTACT_LIMITS},
        },
        profile_leaves={**{f"domainName.{role}.{limit}": int for role in ("generalRequest", "abuse")
                           for limit in ("min_count", "max_count")}},
        presets={PRESET_KEY: _definition("rri-preset.yaml"), STRICT_PRESET_KEY: _definition("rri-strict-preset.yaml")},
        profiles={PROFILE_KEY: _profile()},
    ))
