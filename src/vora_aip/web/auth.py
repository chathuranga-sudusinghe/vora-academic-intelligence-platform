"""The routes for sign-in, the session and sign-out (W1)."""

import hmac
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel, Field, SecretStr, field_validator

from vora_aip.identity.sessions import SessionEndedError, csrf_token, read_session, sign_out
from vora_aip.identity.sign_in import sign_in
from vora_aip.web.errors import Problem, ProblemError
from vora_aip.web.requests import request_id_of

# A browser accepts a name with this prefix only over HTTPS or on this machine, for one host.
SESSION_COOKIE = "__Host-vora_session"
CSRF_HEADER = "X-CSRF-Token"

router = APIRouter(prefix="/auth")


def _problems(*statuses: int) -> dict[int | str, dict[str, Any]]:
    """Describe the errors of a route. Every route can also fail in an unexpected way."""
    return {status: {"model": Problem} for status in (*statuses, 500)}


class Credentials(BaseModel):
    """What the person types. The institution is not asked for (D36)."""

    username: str = Field(min_length=1, max_length=255, pattern=r"^[^\x00]*$")
    password: SecretStr = Field(min_length=1, max_length=1024)

    @field_validator("password")
    @classmethod
    def _refuse_broken_text(cls, value: SecretStr) -> SecretStr:
        # JSON can hold half of a character pair, which has no UTF-8 form. Pydantic refuses it in
        # ordinary text, but not in a secret.
        if any("\ud800" <= character <= "\udfff" for character in value.get_secret_value()):
            raise ValueError("the text holds a character that cannot be used")
        return value


class CurrentSession(BaseModel):
    """The signed-in person, and the token that their changes send back."""

    full_name: str
    role: Literal["staff", "administrator"]
    csrf_token: str


def _require_trusted_origin(request: Request) -> None:
    """Refuse a request of another site, on a route that is used before a session exists."""
    if request.headers.getlist("Origin") != [request.app.state.settings.trusted_origin]:
        raise ProblemError(403, "origin_refused", "This request did not come from the platform.")


def _session_id(request: Request) -> str:
    session_id = request.cookies.get(SESSION_COOKIE)
    if not session_id:
        raise SessionEndedError
    return session_id


SessionId = Annotated[str, Depends(_session_id)]


def _require_csrf_token(request: Request, session_id: SessionId) -> None:
    """Refuse a change that does not carry the token of its own session."""
    sent = request.headers.get(CSRF_HEADER, "")
    if not hmac.compare_digest(sent.encode(), csrf_token(session_id).encode()):
        raise ProblemError(403, "csrf_failed", "Open the page again, then repeat this step.")


@router.post(
    "/sign-in",
    status_code=204,
    dependencies=[Depends(_require_trusted_origin)],
    responses=_problems(400, 401, 403, 413, 422, 429, 503),
)
async def post_sign_in(request: Request, credentials: Credentials) -> Response:
    """Start a session. The answer sets its cookie and has no body."""
    state = request.app.state
    session_id = await sign_in(
        state.database_pool,
        state.passwords,
        institution_identifier=state.settings.institution_identifier,
        username=credentials.username,
        password=credentials.password.get_secret_value(),
        address=request.client.host if request.client else None,
        earlier_session_id=request.cookies.get(SESSION_COOKIE),
        request_id=request_id_of(request),
    )
    response = Response(status_code=204)
    response.set_cookie(
        SESSION_COOKIE, session_id, path="/", secure=True, httponly=True, samesite="lax"
    )
    return response


@router.get("/session", responses=_problems(401, 503))
async def get_session(request: Request, session_id: SessionId) -> CurrentSession:
    """Return the signed-in person. This counts as use of the session."""
    staff = await read_session(request.app.state.database_pool, session_id)
    return CurrentSession(
        full_name=staff.full_name, role=staff.role, csrf_token=csrf_token(session_id)
    )


@router.post(
    "/sign-out",
    status_code=204,
    dependencies=[Depends(_require_csrf_token)],
    responses=_problems(401, 403, 413, 503),
)
async def post_sign_out(request: Request, session_id: SessionId) -> Response:
    """End the session and remove its cookie."""
    await sign_out(request.app.state.database_pool, session_id, request_id_of(request))
    response = Response(status_code=204)
    response.delete_cookie(SESSION_COOKIE, path="/", secure=True, httponly=True, samesite="lax")
    return response
