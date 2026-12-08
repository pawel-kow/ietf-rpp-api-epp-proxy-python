import importlib
from dataclasses import dataclass, field
from typing import Callable, Mapping, Sequence

from registry_adapter.epp.epp_extensions.built_in import BUILT_IN
from registry_adapter.epp.epp_extensions.epp_extension import EppExtension
from registry_adapter.epp.epp_extensions.error_data import register_error_data


@dataclass(frozen=True)
class EppExtensionPart:
    """The EPP part of an RPP extension: the EPP extensions it is built on, the gateways it gives a session, and the hooks by
    which it takes part in the commands of an object. The mapping is not one to one: a part may use several EPP extensions, and
    the parts of several RPP extensions the same one.

    The module of an extension (`registry_adapter.epp.extensions.<name>`) has `EPP_EXTENSIONS` (a sequence of `EppExtension`,
    which the login names where the greeting offers them), and may have `gateways(client, ns_map, parts)` (an extension with
    objects, processes or handlers; `parts` are those of every extension of the backend, for the hooks of other extensions) and
    `MEMBERS`: the `MemberHook`s by object (`domainName`, `contact`, `host`), which the object's gateway calls through
    `MemberHooks`. It may also have `ERROR_DATA(result)`, which reads the error object the extension adds to `errors` from
    the `<result>` of an error reply (a dict, empty for none)."""
    extension_id: str
    epp_extensions: tuple[EppExtension, ...]
    gateways: Callable[[object, dict[str, str], Sequence["EppExtensionPart"]], object] | None = None
    members: Mapping[str, object] = field(default_factory=dict)


def load_extension_parts(modules: dict[str, str], needing_gateways=frozenset()) -> list[EppExtensionPart]:
    """Imports the module of each registered extension that the EPP backend holds (by extension id). An extension that has
    objects, processes or handlers (`needing_gateways`) must have `gateways(client, ns_map, parts)`."""
    parts = []
    for extension_id, path in modules.items():
        try:
            module = importlib.import_module(path)
            parts.append(EppExtensionPart(extension_id=extension_id, epp_extensions=tuple(module.EPP_EXTENSIONS),
                                          gateways=getattr(module, "gateways", None),
                                          members=dict(getattr(module, "MEMBERS", {}))))
            if hasattr(module, "ERROR_DATA"):
                register_error_data(extension_id, module.ERROR_DATA)
        except (ImportError, AttributeError) as e:
            raise ValueError(f"The EPP part {path!r} of the extension {extension_id} cannot be loaded: {e}") from e
        if extension_id in needing_gateways and parts[-1].gateways is None:
            raise ValueError(f"The EPP part {path!r} of the extension {extension_id} has no gateways(client, ns_map, parts), "
                             f"which an extension with objects, processes or handlers needs")
    return parts


def needed_extensions(parts: Sequence[EppExtensionPart]) -> tuple[EppExtension, ...]:
    """The EPP extensions the parts use, each once, in their order."""
    return tuple(dict.fromkeys(extension for part in parts for extension in part.epp_extensions))


def login_extensions(parts: Sequence[EppExtensionPart]) -> tuple[str, ...]:
    """The URIs of the EPP extensions the proxy uses: the built-in ones, then those of the parts, each once."""
    return tuple(dict.fromkeys(extension.uri for extension in (*BUILT_IN, *needed_extensions(parts))))


def namespace_prefixes(parts: Sequence[EppExtensionPart], ns_map: dict[str, str]) -> dict[str, str]:
    """`ns_map` (`rpp_epp_ns_map`) with the prefix of each EPP extension of the parts whose URI it does not name. A prefix it
    already uses for another URI is a configuration that cannot hold, and stops the app."""
    prefixes = dict(ns_map)
    for extension in needed_extensions(parts):
        if extension.uri in prefixes.values():
            continue
        if extension.prefix in prefixes:
            raise ValueError(f"rpp_epp_ns_map: the prefix {extension.prefix!r} of the EPP extension {extension.uri} names "
                             f"{prefixes[extension.prefix]}; give the extension a prefix of its own")
        prefixes[extension.prefix] = extension.uri
    return prefixes
