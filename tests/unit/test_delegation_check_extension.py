"""The delegation check extension (docs/extensions/delegation-check-extension.md): its flows over a fake gateway, and its Process
Object over the wire of the app composed for RRI, where a Read is a domain INFO and a Create an INFO and an UPDATE with its data."""
import re

import pytest

from core.model.domain.domains import Domain
from core.result.error_response import ErrorResponse
from core.result.operation_response import OperationResponse
from core.result.result_code import ResultCode
from extensions.delegation_check.core.flows.delegation_check_flows import read_delegation_check, repeat_delegation_check
from extensions.delegation_check.core.model.delegation_check import DelegationCheck
from registry_adapter.rri.commands.domain.common import domain_from_rri, state_of_domain
from registry_adapter.rri.extensions.delegation_check.commands.delegation_check.info import delegation_check_from_rri
from registry_adapter.rri.member_hooks import MemberHooks
from registry_adapter.rri.xml.generated.domain_5_0 import InfoData
from registry_adapter.rri.xml.codec import str_to_rri
from tests.helper.fake_rri_client import error, reply
from tests.helper.profiles import RRI_PARTS
from tests.unit.test_presets_wire import BASE, rri_client
from tests.unit.test_rri_adapter import NAME, REPLIES
from tests.unit.test_rri_wire import BODY_HEADERS, HEADERS, setup

URL = f"/domainNames/{NAME}/processes/delegationCheckProcesses"
LATEST = f"{URL}/latest"
BODY = {"@type": "delegationCheckProcess"}

# The domain INFO of the adapter's tests, with an NS with glue (IPv4 and IPv6) and a DNSKEY added.
GLUE = ('<dnsentry:dnsentry xsi:type="dnsentry:NS"><dnsentry:owner>rpp-exp-caa50f65.de.</dnsentry:owner><dnsentry:rdata>'
        '<dnsentry:nameserver>ns1.rpp-exp-caa50f65.de</dnsentry:nameserver><dnsentry:address>192.0.2.53</dnsentry:address>'
        '<dnsentry:addressV6>2001:db8::53</dnsentry:addressV6></dnsentry:rdata></dnsentry:dnsentry>'
        '<dnsentry:dnsentry xsi:type="dnsentry:DNSKEY"><dnsentry:owner>rpp-exp-caa50f65.de.</dnsentry:owner><dnsentry:rdata>'
        '<dnsentry:flags>257</dnsentry:flags><dnsentry:protocol>3</dnsentry:protocol><dnsentry:algorithm>13</dnsentry:algorithm>'
        '<dnsentry:publicKey>AQAB</dnsentry:publicKey></dnsentry:rdata></dnsentry:dnsentry>')

INFO_DATA = (REPLIES / "domain_info.xml").read_text().replace("<domain:registrationDate>", GLUE + "<domain:registrationDate>")


def info(status="failed", expire="2026-12-31T10:15:00+01:00", regacc="DENIC-1000022"):
    """A domain INFO of the status, with the deadline `expire` of a failed one and the sponsor `regacc`."""
    data = INFO_DATA.replace("<domain:status>pendingCreate</domain:status>", f"<domain:status>{status}</domain:status>")
    if expire:
        data = data.replace("<domain:regAcc>", f"<domain:expire>{expire}</domain:expire><domain:regAcc>")
    if regacc is None:      # a domain in its redemption period: no regAcc
        data = re.sub(r"<domain:regAcc>.*?</domain:regAcc>", "", data, flags=re.S)
    return reply(data=data.replace("<domain:regAccId>DENIC-1000022<", f"<domain:regAccId>{regacc}<"))


# the flows, over a gateway that is not RRI's

class FakeGateway:
    def __init__(self, check, repeated=None):
        self.check, self.repeated, self.repeats = check, repeated, []

    def info(self, name, client_transaction_id=None):
        return OperationResponse(code=ResultCode.COMMAND_COMPLETED_SUCCESSFULLY, msg="ok", server_transaction_id="s",
                                 client_transaction_id=client_transaction_id, payload=self.check)

    def repeat(self, check, client_transaction_id=None):
        self.repeats.append(check)
        return self.repeated or OperationResponse(code=ResultCode.COMMAND_COMPLETED_SUCCESSFULLY, msg="ok",
                                                  server_transaction_id="s2", client_transaction_id=client_transaction_id)


class FakeBackend:
    sponsor_id = "Sponsor-1"

    def __init__(self, gateway):
        self.gateway = gateway

    def extension(self, extension_id):
        return type("Gateways", (), {"delegation_checks": self.gateway})()


def check(sponsor="SPONSOR-1", failed=True):
    return DelegationCheck(domain=Domain(name="a.example", clID=sponsor), sponsor_id=sponsor, failed=failed,
                           deletion_deadline="2026-12-31T10:15:00.000000Z" if failed else None)


def test_the_sponsor_compares_without_case_before_the_state():
    backend = FakeBackend(FakeGateway(check(failed=False)))

    assert read_delegation_check(backend, "a.example", "c1").code == ResultCode.OBJECT_DOES_NOT_EXIST
    other = FakeBackend(FakeGateway(check(sponsor="other", failed=False)))
    assert read_delegation_check(other, "a.example", "c1").code == ResultCode.AUTHORIZATION_ERROR
    assert repeat_delegation_check(other, "a.example", "c1").code == ResultCode.AUTHORIZATION_ERROR
    assert other.gateway.repeats == []


def test_a_failed_domain_without_a_named_sponsor_cannot_be_verified_and_one_that_is_not_failed_is_answered_by_its_state():
    unnamed = FakeBackend(FakeGateway(check(sponsor=None)))
    assert read_delegation_check(unnamed, "a.example", "c1").code == ResultCode.AUTHORIZATION_ERROR
    assert repeat_delegation_check(unnamed, "a.example", "c1").code == ResultCode.AUTHORIZATION_ERROR
    assert unnamed.gateway.repeats == []

    redeemed = FakeBackend(FakeGateway(check(sponsor=None, failed=False)))
    assert read_delegation_check(redeemed, "a.example", "c1").code == ResultCode.OBJECT_DOES_NOT_EXIST
    assert repeat_delegation_check(redeemed, "a.example", "c1").code == ResultCode.OBJECT_STATUS_PROHIBITS_OPERATION
    assert redeemed.gateway.repeats == []


def test_a_repeat_of_a_domain_that_is_not_failed_repeats_nothing():
    backend = FakeBackend(FakeGateway(check(failed=False)))

    response = repeat_delegation_check(backend, "a.example", "c1")

    assert isinstance(response, ErrorResponse) and response.code == ResultCode.OBJECT_STATUS_PROHIBITS_OPERATION
    assert backend.gateway.repeats == []


def test_a_repeat_is_passed_and_a_refused_one_is_the_gateways_refusal():
    backend = FakeBackend(FakeGateway(check()))
    assert repeat_delegation_check(backend, "a.example", "c1").payload.result == "passed"
    assert backend.gateway.repeats == [backend.gateway.check]

    refusal = ErrorResponse(code=ResultCode.PARAMETER_VALUE_POLICY_ERROR, msg="no", server_transaction_id="s", client_transaction_id="c1")
    assert repeat_delegation_check(FakeBackend(FakeGateway(check(), refusal)), "a.example", "c1") is refusal


# the INFO state is what the UPDATE states again

def test_the_state_of_the_update_is_what_the_info_held():
    data = str_to_rri(info()).transaction.data.other_element[0]
    members = MemberHooks(RRI_PARTS, "domainName")
    held = delegation_check_from_rri(data, members)

    assert held.failed and held.deletion_deadline == "2026-12-31T09:15:00.000000Z"
    state = state_of_domain(held.domain, members)
    fields = state.fields(NAME)
    # holders and the request contacts (an extension's member), by role and handle, as the INFO listed them
    assert sorted((str(c.role.value), c.value) for c in fields["contact"]) == [
        ("abusecontact", "DENIC-1000022-GENREQ"), ("generalrequest", "DENIC-1000022-GENREQ"), ("holder", "DENIC-1000022-HOLDER")]
    # the DNS data: the same entries as the INFO's, so the UPDATE changes nothing
    again = state_of_domain(domain_from_rri(data, None, members), members)
    assert again.key() == state.key()
    # the DNS data, written out: the entries of the UPDATE are the ones of the INFO
    owner = "rpp-exp-caa50f65.de."
    entries = {type(e).__name__: e for e in fields["dnsentry"]}
    assert len(fields["dnsentry"]) == 5 and sorted(entries) == ["A", "Aaaa", "Dnskey", "Mx", "Ns"]
    ns = next(e for e in fields["dnsentry"] if type(e).__name__ == "Ns")
    assert (ns.owner, ns.rdata.nameserver, ns.rdata.address, ns.rdata.address_v6) == (
        owner, "ns1.rpp-exp-caa50f65.de", ["192.0.2.53"], ["2001:db8::53"])
    key = next(e for e in fields["dnsentry"] if type(e).__name__ == "Dnskey")
    assert (key.owner, key.rdata.flags, key.rdata.protocol, key.rdata.algorithm, key.rdata.public_key) == (owner, 257, 3, 13, b"\x01\x00\x01")
    a = next(e for e in fields["dnsentry"] if type(e).__name__ == "A")
    assert (a.owner, a.rdata.address) == (owner, "192.0.2.10")
    aaaa = next(e for e in fields["dnsentry"] if type(e).__name__ == "Aaaa")
    assert (aaaa.owner, aaaa.rdata.address) == ("www." + owner, "2001:db8::1")
    mx = next(e for e in fields["dnsentry"] if type(e).__name__ == "Mx")
    assert (mx.owner, mx.rdata.preference, mx.rdata.exchange) == (owner, 10, owner)


# the wire

def test_read_returns_failed_with_the_deadline_after_one_info():
    client, clients = setup(info())

    response = client.get(LATEST, headers=HEADERS)

    assert response.status_code == 200, response.text
    assert response.json() == {"@type": "delegationCheckProcess", "result": "failed", "deletionDeadline": "2026-12-31T09:15:00.000000Z"}
    assert len(clients[0].sent) == 1 and "<ctid>" not in clients[0].sent[0]


def test_read_of_a_failed_domain_without_expire_has_no_deadline():
    client, _ = setup(info(expire=None))

    assert client.get(LATEST, headers=HEADERS).json() == {"@type": "delegationCheckProcess", "result": "failed"}


@pytest.mark.parametrize("status", ["connect", "pendingCreate", "serverHold", "redemptionPeriod"])
def test_read_of_a_domain_that_is_not_failed_is_not_found(status):
    client, _ = setup(info(status, expire=None))

    response = client.get(LATEST, headers=HEADERS)

    assert response.status_code == 404 and response.headers["RPP-Code"] == "02303"


@pytest.mark.parametrize("status", ["failed", "connect"])
def test_another_client_is_refused_in_any_state_on_read_and_create(status):
    for method in ("GET", "POST"):
        client, clients = setup(info(status, regacc="DENIC-1000099"))

        response = client.request(method, LATEST if method == "GET" else URL, json=BODY if method == "POST" else None,
                                  headers=BODY_HEADERS if method == "POST" else HEADERS)

        assert response.status_code == 403 and response.headers["RPP-Code"] == "02201", response.text
        assert len(clients[0].sent) == 1


def test_create_sends_info_then_update_with_the_data_of_the_info():
    client, clients = setup(info(), reply(stid="sv-update"))

    response = client.post(URL, json=BODY, headers=BODY_HEADERS)

    assert response.status_code == 200, response.text
    assert "Location" not in response.headers
    assert response.json() == {"@type": "delegationCheckProcess", "result": "passed"}
    sent = clients[0].sent
    assert len(sent) == 2 and "<domain:info" in sent[0] and "<domain:update" in sent[1] and "<ctid>cl-1</ctid>" in sent[1]
    for expected in ("DENIC-1000022-HOLDER", "DENIC-1000022-GENREQ", 'role="abusecontact"', 'role="generalrequest"', "192.0.2.10",
                     "2001:db8::1", "<dnsentry:preference>10</dnsentry:preference>", "<dnsentry:nameserver>ns1.rpp-exp-caa50f65.de</dnsentry:nameserver>",
                     "<dnsentry:address>192.0.2.53</dnsentry:address>", "<dnsentry:addressV6>2001:db8::53</dnsentry:addressV6>",
                     "<dnsentry:algorithm>13</dnsentry:algorithm>", "<dnsentry:publicKey>AQAB</dnsentry:publicKey>"):
        assert expected in sent[1], expected


@pytest.mark.parametrize("code", ["53300102902", "53300102912", "56300108812", "63300102913"])
def test_a_failing_check_is_refused_with_the_domain_unchanged(code):
    client, clients = setup(info(), error(code, "The name servers do not serve the domain"))

    response = client.post(URL, json=BODY, headers=BODY_HEADERS)

    assert response.status_code == 422 and response.headers["RPP-Code"] == "02306", response.text
    assert len(clients[0].sent) == 2


def message(level, code):
    return f'<tr:message level="{level}" code="{code}"><tr:text>text</tr:text><tr:argument>2026-12-03T21:20:12+01:00</tr:argument></tr:message>'


@pytest.mark.parametrize("codes", [["33300102900"], ["53300102912"], ["33300102900", "53300102912", "53300102912"]])
def test_a_check_that_fails_again_on_a_failed_domain_is_the_success_with_the_check_named_in_its_warnings(codes):
    # MTEST (2026-12-02): the UPDATE of a failed domain whose name servers still fail answers `success`, with the warnings
    client, clients = setup(info(), reply(messages="".join(message("warning", code) for code in codes)))

    response = client.post(URL, json=BODY, headers=BODY_HEADERS)

    assert response.status_code == 422 and response.headers["RPP-Code"] == "02306", response.text
    assert len(clients[0].sent) == 2


def test_the_problem_names_the_predelegation_code_when_both_codes_are_present():
    client, _ = setup(info(), reply(messages=message("warning", "33300102900") + message("warning", "53300102912")))

    response = client.post(URL, json=BODY, headers=BODY_HEADERS)

    assert response.status_code == 422 and "53300102912" in response.json()["detail"], response.text


def test_a_success_with_an_unrelated_warning_is_a_passed_check():
    client, _ = setup(info(), reply(messages=message("warning", "33300000001")))

    response = client.post(URL, json=BODY, headers=BODY_HEADERS)

    assert response.status_code == 200 and response.json() == {"@type": "delegationCheckProcess", "result": "passed"}


def test_a_domain_without_a_regacc_is_answered_by_its_state():
    client, clients = setup(info("redemptionPeriod", expire=None, regacc=None))
    assert client.get(LATEST, headers=HEADERS).status_code == 404 and len(clients[0].sent) == 1

    client, clients = setup(info("redemptionPeriod", expire=None, regacc=None))
    response = client.post(URL, json=BODY, headers=BODY_HEADERS)
    assert response.status_code == 409 and response.headers["RPP-Code"] == "02304" and len(clients[0].sent) == 1


def test_a_technical_problem_of_the_check_is_not_mapped():
    client, _ = setup(info(), error("53300100021", "Technical problem, try again later"))

    response = client.post(URL, json=BODY, headers=BODY_HEADERS)

    assert response.status_code == 500, response.text


@pytest.mark.parametrize("status", ["connect", "pendingCreate", "serverHold", "redemptionPeriod"])
def test_create_for_a_domain_that_is_not_failed_sends_no_update(status):
    client, clients = setup(info(status, expire=None))

    response = client.post(URL, json=BODY, headers=BODY_HEADERS)

    assert response.status_code == 409 and response.headers["RPP-Code"] == "02304", response.text
    assert len(clients[0].sent) == 1


def test_a_domain_that_is_not_found_is_not_found():
    client, _ = setup(error("63300062009", "Domain doesn't exist"))

    assert client.get(LATEST, headers=HEADERS).status_code == 404


@pytest.mark.parametrize("body", [{"@type": "delegationCheckProcess", "result": "passed"}, {"@type": "releaseProcess"}])
def test_an_invalid_create_is_a_bad_request_and_sends_nothing(body):
    client, clients = setup()

    response = client.post(URL, json=body, headers=BODY_HEADERS)

    assert response.status_code == 400, response.text
    assert all(not c.sent for c in clients)


@pytest.mark.parametrize("method, url", [("GET", URL), ("GET", f"{URL}/p1"), ("DELETE", f"{URL}/latest"), ("DELETE", f"{URL}/p1")])
def test_the_other_operations_are_not_implemented(method, url):
    client, clients = setup()

    response = client.request(method, url, headers=HEADERS)

    assert response.status_code == 501 and response.headers["RPP-Code"] == "02101", response.text
    assert all(not c.sent for c in clients)


def test_a_preset_without_the_extension_refuses_the_path():
    headers = {**BODY_HEADERS, "RPP-Preset": f"preset={BASE};version=1.0"}

    response = rri_client().post(URL, json=BODY, headers=headers)

    assert response.status_code == 400 and response.headers["RPP-Code"] == "02001", response.text
