"""The EPP part of the SIDN EPP extension (docs/extensions/sidn-epp-extension.md): the `properties` of a domain name, a
contact and a host, as the CIRA Fury-2.1 EPP extension.

A create sends each property with its value. An update cannot change a value: it removes the old one and adds the new one,
and removes a property that is no longer wanted with `remAll`."""
import logging

from extensions.sidn_epp.core.model.properties import Properties
from registry_adapter.epp.epp_extensions.epp_extension import EppExtension
from registry_adapter.epp.extensions.sidn_epp import fury_2_1 as fury
from registry_adapter.epp.xml.extension_elements import find_extension

logger = logging.getLogger(__name__)

FURY = EppExtension(uri="urn:ietf:params:xml:ns:fury-2.1", prefix="fury")

EPP_EXTENSIONS = (FURY,)

EPP_NS = "urn:ietf:params:xml:ns:epp-1.0"


def _values(properties) -> dict[str, str]:
    return properties.values if isinstance(properties, Properties) else {}


def _with_values(values: dict[str, str]) -> fury.Properties:
    return fury.Properties(property=[fury.Property(key=key, value=[fury.Value(value=value)]) for key, value in values.items()])


class PropertyHooks:
    """The hooks of the part for the domain name, the contact and the host."""

    def create(self, value) -> list:
        values = _values(value)
        return [fury.Create(properties=_with_values(values))] if values else []

    def update(self, change) -> list:
        before, after = _values(change.before), _values(change.after)
        add = {key: value for key, value in after.items() if before.get(key) != value}
        replaced = [fury.Property(key=key, value=[fury.Value(value=before[key])]) for key in add if key in before]
        removed = [fury.Property(key=key, rem_all=True) for key in before if key not in after]
        rem = fury.Properties(property=[*replaced, *removed])
        if not add and not rem.property:
            return []
        return [fury.Update(
            add=fury.Add(properties=_with_values(add)) if add else None,
            rem=fury.Rem(properties=rem) if rem.property else None,
        )]

    def read(self, epp) -> Properties:
        """The properties of the object, none when the reply has none: a full update without the member then changes nothing."""
        info = find_extension(epp, fury.Info)
        values = {}
        for prop in (info.properties.property if info is not None and info.properties is not None else []):
            values[prop.key] = prop.value[0].value if prop.value else ""
        return Properties(values=values)


ERROR_TYPE = "urn:nl:sidn:rpp:error"


def ERROR_DATA(result) -> dict:
    """The error object of the extension for the first `<extValue>` of an error: `result` is the Fury `ciraCode` (an
    integer) and `reason` the `<reason>` of that `extValue`. An `extValue` without a numeric `ciraCode` gives none."""
    if result is None:
        logger.debug("sidn_epp: no <result> element to read an extValue from")
        return {}
    ext_value = result.find(f"{{{EPP_NS}}}extValue")
    if ext_value is None:
        logger.debug("sidn_epp: the error result has no <extValue>")
        return {}
    code = ext_value.find(f"{{{EPP_NS}}}value/{{{FURY.uri}}}ciraCode")
    text = code.text.strip() if code is not None and code.text else ""
    if not text.isdigit():
        logger.debug("sidn_epp: the <extValue> has no numeric fury:ciraCode (found %r)", text or None)
        return {}
    error = {"type": ERROR_TYPE, "result": int(text)}
    reason = ext_value.findtext(f"{{{EPP_NS}}}reason")
    if reason:
        error["reason"] = reason
    logger.debug("sidn_epp: read the error object %s from the <extValue>", error)
    return error


_HOOKS = PropertyHooks()

MEMBERS = {"domainName": _HOOKS, "contact": _HOOKS, "host": _HOOKS}
