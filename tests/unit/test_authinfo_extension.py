"""The authinfo extension next to the rri extension (docs/extensions/authinfo-extension.md): both extend the base definition
`processes.read`, the data of its message types, and what it adds to the backend profile."""
import pytest
from jsonschema import ValidationError

from rpp.mapping.message.messages import model_to_rpp
from rpp.schema.validator import validate_schema
from tests.helper.profiles import RRI_PROFILE
from tests.unit.test_rri_messages import backend, queue

pytestmark = pytest.mark.lazy_schemas

REFERENCE = {"@type": "authInfoProcess", "processId": "1"}


def test_the_processes_of_the_domain_read_hold_the_processes_of_both_extensions():
    processes = {"@type": "processes", "authInfoProcess": [REFERENCE], "authInfoDirectToRegistrantProcess": [{"@type": "authInfoDirectToRegistrantProcess", "processId": "2"}],
                 "verificationProcess": [{"@type": "verificationProcess", "processId": "3"}],
                 "releaseProcess": [{"@type": "releaseProcess", "processId": "4"}]}

    validate_schema("processes.read", processes, extensions=RRI_PROFILE.extensions)

    for member in list(processes)[1:]:
        validate_schema("processes.read", {"@type": "processes", member: processes[member]}, extensions=RRI_PROFILE.extensions)
    with pytest.raises(ValueError, match="Undeclared property: 'other'"):
        validate_schema("processes.read", {"@type": "processes", "authInfoProcess": [REFERENCE], "other": []}, extensions=RRI_PROFILE.extensions)
    with pytest.raises(ValidationError):
        validate_schema("processes.read", {"@type": "processes", "authInfoProcess": [{"@type": "releaseProcess", "processId": "1"}]},
                        extensions=RRI_PROFILE.extensions)


def test_without_the_extension_the_processes_of_the_authinfo_are_refused():
    without = tuple(e for e in RRI_PROFILE.extensions if not e.endswith(".authinfo"))

    validate_schema("processes.read", {"@type": "processes", "releaseProcess": [{"@type": "releaseProcess", "processId": "4"}]},
                    extensions=without)
    with pytest.raises(ValueError, match="Undeclared property: 'authInfoProcess'"):
        validate_schema("processes.read", {"@type": "processes", "authInfoProcess": [REFERENCE]}, extensions=without)


EXPECTED = {
    "authInfo2Notify": {"@type": "authInfoDirectToRegistrantMessage", "objectType": "domainName", "objectId": "foo.de"},
    "authInfoExpire": {"@type": "authInfoExpiryMessage", "objectType": "domainName", "objectId": "foo.de",
                       "expiryDate": "2026-11-13T23:00:00.000000Z"},
    "authInfo2Delete": {"@type": "authInfoWithdrawalMessage", "objectType": "domainName", "objectId": "foo.de",
                        "notices": [{"@type": "registryNotice", "code": "11300088725", "text": "AuthInfo deleted"},
                                    {"@type": "registryNotice", "code": "11300088726",
                                     "text": "AuthInfo letter could not be delivered"}]},
}

WITHOUT_AUTHINFO = ("de.denic.rpp.rri", "io.github.pawel-kow.rpp.messages", "io.github.pawel-kow.rpp.release")


@pytest.mark.parametrize("msg_type", EXPECTED)
def test_the_data_of_a_message_type_is_what_the_rri_extension_gave_before_the_split(msg_type):
    gateway, _ = backend(queue(msg_type))
    message = gateway.messages.poll().payload.message

    assert model_to_rpp(message, backend_name="RRI", extensions=RRI_PROFILE.extensions)["data"] == EXPECTED[msg_type]


@pytest.mark.parametrize("msg_type", EXPECTED)
def test_a_preset_without_the_extension_gets_a_service_notice_and_with_it_the_message_type(msg_type):
    gateway, _ = backend(queue(msg_type))
    message = gateway.messages.poll().payload.message

    without = model_to_rpp(message, backend_name="RRI", extensions=WITHOUT_AUTHINFO)
    with_it = model_to_rpp(message, backend_name="RRI", extensions=(*WITHOUT_AUTHINFO, "io.github.pawel-kow.rpp.authinfo"))

    assert without["data"]["@type"] == "serviceNoticeMessage"
    assert with_it["data"]["@type"] == EXPECTED[msg_type]["@type"]


def test_the_leaves_of_the_profile_are_those_of_both_extensions():
    assert RRI_PROFILE.domainName.processes.authInfoProcess.operations == ("create", "read", "delete")
    assert RRI_PROFILE.domainName.processes.authInfoDirectToRegistrantProcess.operations == ("create", "read")
    assert RRI_PROFILE.domainName.processes.verificationProcess.operations == ("read",)
    assert RRI_PROFILE.domainName.processes.releaseProcess.operations == ("create",)
    assert RRI_PROFILE.domainName.abuse.max_count == 1
