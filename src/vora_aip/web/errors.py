"""Error responses in one format: Problem Details for HTTP APIs (RFC 9457)."""

from collections.abc import Mapping
from http import HTTPStatus
from typing import Literal

import psycopg
import structlog
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException

from vora_aip.identity.attempts import TooManyAttemptsError
from vora_aip.identity.password_rules import PasswordRuleError
from vora_aip.identity.password_setup import OutcomeUnknownError, SetupRefusedError
from vora_aip.identity.passwords import TooBusyError
from vora_aip.identity.sessions import SessionEndedError
from vora_aip.identity.sign_in import SignInRefusedError
from vora_aip.web.requests import request_id_of

logger = structlog.stdlib.get_logger(__name__)


class FieldError(BaseModel):
    """What is wrong with one field. It never repeats the submitted value."""

    field: str
    message: str


class Problem(BaseModel):
    """The body of every error."""

    type: Literal["about:blank"] = "about:blank"
    title: str
    status: int
    detail: str
    code: str
    request_id: str
    errors: list[FieldError] | None = None


class ProblemError(Exception):
    """An error that a route or one of its checks answers with."""

    def __init__(self, status: int, code: str, detail: str) -> None:
        super().__init__(code)
        self.status = status
        self.code = code
        self.detail = detail


def problem_response(
    request: Request,
    status: int,
    code: str,
    detail: str,
    *,
    headers: Mapping[str, str] | None = None,
    errors: list[FieldError] | None = None,
) -> JSONResponse:
    """Return an error in the standard format."""
    body = Problem(
        title=HTTPStatus(status).phrase,
        status=status,
        detail=detail,
        code=code,
        request_id=str(request_id_of(request)),
        errors=errors,
    )
    sent = dict(headers or {})
    if status == HTTPStatus.UNAUTHORIZED:
        # HTTP requires a scheme here. With a name of its own, the browser opens no sign-in box.
        sent["WWW-Authenticate"] = "Session"
    return JSONResponse(
        body.model_dump(exclude_none=True),
        status,
        headers=sent,
        media_type="application/problem+json",
    )


def unexpected_error(request: Request) -> JSONResponse:
    """Return the answer to a failure that no code expected."""
    return problem_response(
        request, 500, "unexpected_error", "Something went wrong. Try again later."
    )


def request_too_large(request: Request) -> JSONResponse:
    """Return the answer to a request whose body is over the limit."""
    return problem_response(request, 413, "request_too_large", "The request is too large.")


async def _problem(request: Request, error: ProblemError) -> JSONResponse:
    return problem_response(request, error.status, error.code, error.detail)


async def _sign_in_refused(request: Request, _: SignInRefusedError) -> JSONResponse:
    return problem_response(
        request, 401, "sign_in_failed", "The user name or the password is not right."
    )


async def _setup_refused(request: Request, _: SetupRefusedError) -> JSONResponse:
    return problem_response(
        request,
        401,
        "setup_failed",
        "The user name or the code is not right, or the code is no longer valid.",
    )


async def _password_refused(request: Request, error: PasswordRuleError) -> JSONResponse:
    return problem_response(
        request,
        422,
        "invalid_fields",
        "Choose another password.",
        errors=[FieldError(field="new_password", message=str(error))],
    )


async def _outcome_unknown(request: Request, _: OutcomeUnknownError) -> JSONResponse:
    logger.error("outcome_unknown")
    return problem_response(
        request,
        500,
        "outcome_unknown",
        "It is not certain that the password was saved. Try to sign in with it.",
    )


async def _session_ended(request: Request, _: SessionEndedError) -> JSONResponse:
    return problem_response(request, 401, "session_ended", "Sign in to continue.")


async def _too_many_attempts(request: Request, error: TooManyAttemptsError) -> JSONResponse:
    logger.warning("attempt_limit_reached", limit=error.kind)
    return problem_response(
        request,
        429,
        "too_many_requests",
        "There were too many attempts. Wait before you try again.",
        headers={"Retry-After": str(error.retry_after_seconds)},
    )


def unavailable(
    request: Request,
    error: Exception,
    detail: str = "The service is busy or not available. Try again.",
) -> JSONResponse:
    """Return the answer when the service is busy or its database cannot be used."""
    logger.warning("service_unavailable", error_type=type(error).__name__)
    return problem_response(request, 503, "try_again", detail)


async def _unavailable(request: Request, error: Exception) -> JSONResponse:
    return unavailable(request, error)


async def _invalid_request(request: Request, error: RequestValidationError) -> JSONResponse:
    problems = error.errors()
    if any(problem["type"] == "json_invalid" for problem in problems):
        return problem_response(request, 400, "malformed_request", "The request could not be read.")
    # Only the place and the rule are sent. The other parts can hold the submitted value.
    fields = [
        FieldError(
            field=".".join(str(part) for part in problem["loc"][1:]) or str(problem["loc"][0]),
            message=problem["msg"],
        )
        for problem in problems
    ]
    return problem_response(
        request, 422, "invalid_fields", "Some values are missing or not right.", errors=fields
    )


async def _http_error(request: Request, error: HTTPException) -> JSONResponse:
    """Change the errors of the framework itself, such as an unknown address."""
    if error.status_code == 413:
        return request_too_large(request)
    code, detail = {
        400: ("malformed_request", "The request could not be read."),
        404: ("not_found", "There is nothing at this address."),
        405: ("method_not_allowed", "This address does not accept this kind of request."),
    }.get(error.status_code, ("request_refused", "The request was refused."))
    return problem_response(request, error.status_code, code, detail, headers=error.headers)


def add_error_handlers(app: FastAPI) -> None:
    """Answer every known error in the standard format."""
    app.exception_handler(ProblemError)(_problem)
    app.exception_handler(SignInRefusedError)(_sign_in_refused)
    app.exception_handler(SetupRefusedError)(_setup_refused)
    app.exception_handler(PasswordRuleError)(_password_refused)
    app.exception_handler(OutcomeUnknownError)(_outcome_unknown)
    app.exception_handler(SessionEndedError)(_session_ended)
    app.exception_handler(TooManyAttemptsError)(_too_many_attempts)
    app.exception_handler(TooBusyError)(_unavailable)
    # It covers a lost connection, a full pool and a statement that took too long.
    app.exception_handler(psycopg.OperationalError)(_unavailable)
    app.exception_handler(RequestValidationError)(_invalid_request)
    app.exception_handler(HTTPException)(_http_error)
