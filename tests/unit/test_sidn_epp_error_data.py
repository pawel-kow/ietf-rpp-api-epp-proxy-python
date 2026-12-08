"""The error object the SIDN EPP extension adds to `errors` (docs/extensions/sidn-epp-extension.md)."""
import json
from types import SimpleNamespace

import pytest
from connexion import ProblemException

from extensions.sidn_epp.core.extension_id import EXTENSION_ID
from registry_adapter.epp.commands.shared.epp_core import get_epp_error_response
from registry_adapter.epp.extension_part import load_extension_parts
from registry_adapter.epp.extensions import PARTS
from rpp.http.preset_middleware import SELECTED_PRESET, SIGNALLING
from rpp.http.problem import handle_rpp_error, raise_registry_error

load_extension_parts(PARTS)

FURY = "urn:ietf:params:xml:ns:fury-2.1"


def reply(ext_value: str = "", code: str = "2306") -> str:
    return (
        '<epp xmlns="urn:ietf:params:xml:ns:epp-1.0">'
        f'<response><result code="{code}"><msg>Parameter value policy error</msg>{ext_value}</result>'
        '<trID><clTRID>cl-1</clTRID><svTRID>sv-1</svTRID></trID></response></epp>'
    )


def ext_value(cira: str | None, reason: str | None = "Domain name is reserved") -> str:
    code = f'<fury:ciraCode xmlns:fury="{FURY}">{cira}</fury:ciraCode>' if cira is not None else ""
    return f"<extValue><value>{code}</value>{f'<reason>{reason}</reason>' if reason else ''}</extValue>"


def rendered(response, active: tuple[str, ...]) -> dict:
    exc = _raise(response)
    selected = SimpleNamespace(request=SimpleNamespace(id="test-preset", extension_ids=active))
    request = SimpleNamespace(
        context={SELECTED_PRESET: selected, SIGNALLING: SimpleNamespace(problem_headers=lambda _, headers: headers)},
        headers={},
    )
    body = handle_rpp_error(request, exc).body
    return json.loads(body)["errors"]


def _raise(response) -> ProblemException:
    with pytest.raises(ProblemException) as caught:
        raise_registry_error(response)
    return caught.value


def test_the_cira_code_and_reason_are_read_from_the_ext_value():
    response = get_epp_error_response(reply(ext_value("8001")), "cl-1")

    assert response.extension_data == {
        EXTENSION_ID: {"type": "urn:nl:sidn:rpp:error", "result": 8001, "reason": "Domain name is reserved"}}


def test_the_answer_has_a_second_error_object_when_the_extension_is_active():
    first, second = rendered(get_epp_error_response(reply(ext_value("8001")), "cl-1"), (EXTENSION_ID,))

    assert first == {"type": "urn:ietf:params:rpp:error", "result": "02306", "reason": "Parameter value policy error"}
    assert second == {"type": "urn:nl:sidn:rpp:error", "result": 8001, "reason": "Domain name is reserved"}


def test_the_answer_has_one_error_object_when_the_extension_is_not_active():
    errors = rendered(get_epp_error_response(reply(ext_value("8001")), "cl-1"), ())

    assert [error["type"] for error in errors] == ["urn:ietf:params:rpp:error"]


def test_a_reply_without_ext_value_adds_nothing():
    response = get_epp_error_response(reply(), "cl-1")

    assert response.extension_data == {}
    assert len(rendered(response, (EXTENSION_ID,))) == 1


@pytest.mark.parametrize("value", [ext_value(None), ext_value("abc")])
def test_an_ext_value_without_a_numeric_cira_code_adds_nothing(value):
    assert get_epp_error_response(reply(value), "cl-1").extension_data == {}


def test_the_reason_of_the_first_error_is_used_when_the_ext_value_has_none():
    response = get_epp_error_response(reply(ext_value("8001", reason=None)), "cl-1")

    assert response.extension_data == {EXTENSION_ID: {"type": "urn:nl:sidn:rpp:error", "result": 8001}}
    assert rendered(response, (EXTENSION_ID,))[1]["reason"] == "Parameter value policy error"


def test_only_the_first_ext_value_is_read():
    response = get_epp_error_response(reply(ext_value("8001") + ext_value("8002", "other")), "cl-1")

    assert response.extension_data[EXTENSION_ID]["result"] == 8001


def test_an_error_carries_the_preset_when_the_server_sends_no_scope_extensions():
    """uvicorn sends no `extensions` in the ASGI scope (the Starlette test client does): the error handler still sees the
    request's preset."""
    import asyncio

    import httpx

    from core.session.session_pool import SessionPool
    from rpp.http.app import create_app
    from tests.helper.epp_backends import epp_backends
    from tests.helper.fake_epp_client import FakeEppClient
    from tests.helper.profiles import EPP_PROFILE
    from tests.unit.test_host_wire import AUTH, BASE_PRESET, NAME, error

    app = create_app(SessionPool(epp_backends(lambda u, p: FakeEppClient(u, p, replies=(error(2303),)))), EPP_PROFILE)

    async def get():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t") as client:
            return await client.get(f"/hosts/{NAME}", headers={**AUTH, **BASE_PRESET})

    response = asyncio.run(get())
    assert response.status_code == 404
    assert response.headers["RPP-Preset"] == BASE_PRESET["RPP-Preset"]
