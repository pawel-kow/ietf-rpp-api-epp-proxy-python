import logging
from http import HTTPStatus

from connexion import ProblemException
from connexion.lifecycle import ConnexionRequest, ConnexionResponse
from connexion.problem import problem
from starlette.exceptions import HTTPException

from core.result.error_response import ErrorResponse
from core.result.result_code import ResultCode
from rpp.http.headers import problem_headers
from rpp.http.preset_middleware import SELECTED_PRESET, SIGNALLING
from rpp.schema.profile_constraint_violation import ProfileConstraintViolation

logger = logging.getLogger(__name__)

RPP_ERROR_TYPE = "urn:ietf:params:rpp:error"

# Core §18.1 Table 9, for the codes the proxy can receive or produce.
STATUS_BY_RESULT = {
    ResultCode.COMMAND_USE_ERROR: 409,
    ResultCode.UNIMPLEMENTED_COMMAND: 501,
    ResultCode.UNIMPLEMENTED_OPTION: 501,
    ResultCode.UNIMPLEMENTED_EXTENSION: 501,
    ResultCode.BILLING_FAILURE: 402,
    ResultCode.OBJECT_NOT_ELIGIBLE_FOR_RENEWAL: 409,
    ResultCode.OBJECT_NOT_ELIGIBLE_FOR_TRANSFER: 409,
    ResultCode.AUTHENTICATION_ERROR: 401,
    ResultCode.AUTHORIZATION_ERROR: 403,
    ResultCode.INVALID_AUTHORIZATION_INFORMATION: 401,
    ResultCode.OBJECT_PENDING_TRANSFER: 409,
    ResultCode.OBJECT_NOT_PENDING_TRANSFER: 409,
    ResultCode.OBJECT_EXISTS: 409,
    ResultCode.OBJECT_DOES_NOT_EXIST: 404,
    ResultCode.OBJECT_STATUS_PROHIBITS_OPERATION: 409,
    ResultCode.OBJECT_ASSOCIATION_PROHIBITS_OPERATION: 409,
    ResultCode.PARAMETER_VALUE_POLICY_ERROR: 422,
    ResultCode.UNIMPLEMENTED_OBJECT_SERVICE: 501,
    ResultCode.DATA_MANAGEMENT_POLICY_VIOLATION: 422,
    ResultCode.AUTHENTICATION_ERROR_SERVER_CLOSING_CONNECTION: 401,
    ResultCode.SESSION_LIMIT_EXCEEDED_SERVER_CLOSING_CONNECTION: 429,
}


def http_status(code: ResultCode) -> int:
    """Core §18.1: Table 9, then the class mapping of Table 10."""
    if code in STATUS_BY_RESULT:
        return STATUS_BY_RESULT[code]
    return 500 if code.value[0][1] in ("4", "5") else 400


def raise_registry_error(resp: ErrorResponse):
    """Translates an error of the registry, or a refusal before any command, into a Problem Detail."""
    problem_exception = ProblemException(
        status=http_status(resp.code),
        title=resp.code.value[1],
        detail=f"{resp.registry_code} {resp.msg}" if getattr(resp, "registry_code", None) else resp.msg,
        headers=problem_headers(resp.code, resp.server_transaction_id),
    )
    problem_exception.extension_data = getattr(resp, "extension_data", None) or {}
    raise problem_exception


def _default_result(status: int) -> ResultCode:
    if status >= 500:
        return ResultCode.UNIMPLEMENTED_COMMAND if status == 501 else ResultCode.COMMAND_FAILED
    return ResultCode.AUTHENTICATION_ERROR if status == 401 else ResultCode.COMMAND_SYNTAX_ERROR


def profile_constraint_problem(violation: ProfileConstraintViolation) -> ProblemException:
    """Core §Extensions and Profiles of a Request: a broken constraint of an applicable profile is 02308 (422), and the error
    names the profile and the path where it can."""
    code = ResultCode.DATA_MANAGEMENT_POLICY_VIOLATION
    problem_exception = ProblemException(
        status=http_status(code), title=code.value[1], detail=violation.reason, headers=problem_headers(code))
    problem_exception.profile_violation = violation
    return problem_exception


def _error(exc: ProblemException, headers: dict) -> dict:
    error = {"type": RPP_ERROR_TYPE, "result": headers["RPP-Code"], "reason": exc.detail or exc.title}
    violation = getattr(exc, "profile_violation", None)
    if violation is not None:
        error["paths"] = [violation.path]
        if violation.profile is not None:
            error["profile"] = violation.profile
    return error


def _errors(exc: ProblemException, headers: dict, active_extensions=(), preset=None) -> list[dict]:
    """The error object of the answer, then one of each extension that gave one and is active for the request (core §9: the
    `errors` array may hold several). An extension's object has the members of an error object, and the reason of the
    first one where it gave none."""
    first = _error(exc, headers)
    errors = [first]
    for extension_id, member in (getattr(exc, "extension_data", None) or {}).items():
        if extension_id in active_extensions:
            errors.append({"reason": first["reason"], **member})
        else:
            logger.debug("The error object of %s is left out: it is not active for the request (preset: %s, active: %s)",
                         extension_id, preset, list(active_extensions))
    return errors


def handle_rpp_error(request: ConnexionRequest, exc: ProblemException) -> ConnexionResponse:
    """Renders every error as a core §9 Problem Detail with the RPP response headers."""
    headers = {**problem_headers(_default_result(exc.status)), **(exc.headers or {})}
    selected = request.context.get(SELECTED_PRESET)
    if selected is not None:
        headers = request.context[SIGNALLING].problem_headers(selected, headers)
    if "RPP-Cltrid" in request.headers:
        headers["RPP-Cltrid"] = request.headers["RPP-Cltrid"]
    return problem(
        title=exc.title,
        detail=exc.detail,
        status=exc.status,
        type=RPP_ERROR_TYPE,
        instance=exc.instance,
        headers=headers,
        ext={"errors": _errors(exc, headers, selected.request.extension_ids if selected is not None else (),
                               selected.request.id if selected is not None else None)},
    )


def handle_http_exception(request: ConnexionRequest, exc: HTTPException) -> ConnexionResponse:
    """Renders an error of the framework (unknown path, wrong method) as every other error, keeping its headers."""
    try:
        title = HTTPStatus(exc.status_code).phrase
    except ValueError:
        title = "Error"
    return handle_rpp_error(request, ProblemException(
        status=exc.status_code,
        title=title,
        detail=exc.detail,
        headers=dict(exc.headers or {}),
    ))
