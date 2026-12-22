# FastAPI authentication with PyJWT and pwdlib

Password login that issues a signed JWT, and a dependency that resolves the current user from it. Checked against
the FastAPI security tutorial, the PyJWT documentation, and the pwdlib guide on 2026-12-22. Check the documentation
for the installed versions.

Add the packages: `uv add pyjwt 'pwdlib[argon2]' python-multipart`. `python-multipart` is needed only for the form
login route. For RSA or ECDSA signatures use `pyjwt[crypto]`. The stale choices are python-jose and passlib; use
neither.

## Rules

- Every `jwt.decode` call passes an explicit `algorithms` list, fixed in code or configuration. Never derive it from
  the token's own header, and never mix symmetric and asymmetric algorithms in one list.
- Claims are checked only when present. Pass `options={"require": ["exp", "sub"]}` so a token without an expiry is
  rejected instead of living forever.
- The signing key comes from configuration as a secret (`python-configuration`), never from code or a default. For
  HS256 it is at least 32 random bytes; PyJWT warns on a shorter key.
- `sub` is a string that uniquely identifies the user. Convert on the way in and out.
- Hash passwords with `PasswordHash.recommended()` (Argon2). Never store, log, or return a password or its hash.
- When the user does not exist, still verify against a dummy hash, so response time does not reveal which accounts
  exist. Return the same 401 for an unknown user and a wrong password.
- Catch `InvalidTokenError`, the base class of every decode failure, and answer with one fixed 401 that carries
  `WWW-Authenticate: Bearer`.
- Rehash on login when the parameters change: `valid, new_hash = password_hash.verify_and_update(password, hashed)`
  returns a new hash to store, or `None`.

## Tokens, passwords, and the current user

```python
from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash

from app.config import Settings, get_settings
from app.database import SessionDep, User

ALGORITHM = "HS256"  # fixed here, never read from the token header
password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash("not-a-real-password")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")

SettingsDep = Annotated[Settings, Depends(get_settings)]


def create_access_token(user_id: int, settings: Settings) -> str:
    now = datetime.now(UTC)
    claims = {"sub": str(user_id), "iat": now, "exp": now + timedelta(minutes=settings.access_token_minutes)}
    return jwt.encode(claims, settings.jwt_secret.get_secret_value(), algorithm=ALGORITHM)


def verify_password(password: str, hashed: str | None) -> bool:
    # Always run one verification, against a dummy hash when there is no user.
    return password_hash.verify(password, hashed or DUMMY_HASH) and hashed is not None


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)], session: SessionDep, settings: SettingsDep
) -> User:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret.get_secret_value(),
            algorithms=[ALGORITHM],
            options={"require": ["exp", "sub"]},
        )
        user_id = int(payload["sub"])
    except (InvalidTokenError, ValueError):
        raise unauthorized from None
    user = await session.get(User, user_id)
    if user is None:
        raise unauthorized
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
```

`jwt_secret` is a Pydantic `SecretStr` field on the settings class and `access_token_minutes` an `int`.

## Login route

```python
@router.post("/auth/token")
async def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()], session: SessionDep, settings: SettingsDep
) -> Token:
    user = await session.scalar(select(User).where(User.email == form.username))
    if not verify_password(form.password, user.hashed_password if user else None):
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return Token(access_token=create_access_token(user.id, settings))
```

`Token` is a Pydantic model with `access_token: str` and `token_type: str = "bearer"`. The `tokenUrl` given to
`OAuth2PasswordBearer` must be this route's full path.

A protected handler takes `user: CurrentUser`. That proves who is calling, not what they may touch: compare
`user.id` with the owner of the object and raise 403 on a mismatch.

Registration hashes with `password_hash.hash(body.password)`, stores only the hash, and answers a duplicate email
with a fixed 409 message.

## What to test

A valid login, a wrong password, an unknown user, a missing header, a malformed token, a token signed with
`alg=none`, and a token with no `exp`. All but the first must return 401.
