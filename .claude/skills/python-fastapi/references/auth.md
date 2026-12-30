# FastAPI authentication with PyJWT and pwdlib

Password login that issues a signed JWT, and a provider that resolves the current user from it. No version is set
for PyJWT or pwdlib: the code below was run on their current releases on 2026-12-22, so check the documentation for
the installed versions.

Add the packages: `uv add pyjwt 'pwdlib[argon2]' python-multipart`. `python-multipart` is needed only for the form
login route. For RSA or ECDSA signatures use `pyjwt[crypto]`. The stale choices are python-jose and passlib; use
neither.

## Rules

- Every `jwt.decode` call passes an explicit `algorithms` list, fixed in code or configuration. Never derive it from
  the token's own header, and never mix symmetric and asymmetric algorithms in one list.
- Claims are checked only when present. Pass `options={"require": ["exp", "sub"]}` so a token without an expiry is
  rejected instead of living forever.
- The signing key is a `SecretStr` setting with no default (`python-configuration`). For HS256 it is at least 32
  random bytes: declare it `jwt_secret: SecretStr = Field(min_length=32)` so a short one stops startup. PyJWT only
  warns on a shorter key.
- `sub` is a string that uniquely identifies the user. Convert on the way in and out.
- `iat` and `exp` are whole seconds from the injected clock: `clock().timestamp()`. Never read the time inside the
  codec, and never use the standard-library `datetime` for it (`python-timestamps`).
- Hash passwords with `PasswordHash.recommended()` (Argon2). Never store, log, or return a password or its hash.
- When the user does not exist, still verify against a dummy hash, so response time does not reveal which accounts
  exist. Return the same 401 for an unknown user and a wrong password.
- Catch `InvalidTokenError`, the base class of every decode failure, and answer with one fixed 401 that carries
  `WWW-Authenticate: Bearer`.
- Rehash on login when the parameters change: `valid, new_hash = password_hash.verify_and_update(password, hashed)`
  returns a new hash to store, or `None`.

## Where each piece goes

| Piece | Place | Why |
| --- | --- | --- |
| `TokenCodec` | the HTTP adapter | A bearer token is transport detail. The core sees a user ID. |
| `PasswordHasher` | a port in `shop_core/domain/ports.py` | The use case decides when to verify. |
| `PwdlibPasswordHasher` | a driven adapter | The only code that imports pwdlib. |
| `Authenticate`, `GetUser` | `use_cases/` | The login handler and the current-user provider each call one. |

The lifespan builds one `TokenCodec` and one hasher and puts both on `ApiState` as declared fields (`tokens`,
`hasher`): `TokenCodec(settings.jwt_secret, settings.access_token_minutes, utc_now)`. The adapter never reads
`Settings`.

## Tokens and passwords

```python
# --- shop_server/http/tokens.py
ALGORITHM = "HS256"  # fixed here, never read from the token header


class TokenCodec:
    def __init__(self, secret: SecretStr, lifetime_minutes: int, clock: Clock) -> None:
        self._secret = secret
        self._lifetime_minutes = lifetime_minutes
        self._clock = clock

    def issue(self, user_id: UUID) -> str:
        now = self._clock()
        claims = {
            "sub": str(user_id),
            "iat": now.timestamp(),
            "exp": now.add(minutes=self._lifetime_minutes).timestamp(),
        }
        return jwt.encode(claims, self._secret.get_secret_value(), algorithm=ALGORITHM)

    def subject(self, token: str) -> UUID:
        """Return the user ID. Raises InvalidTokenError or ValueError."""
        payload = jwt.decode(
            token,
            self._secret.get_secret_value(),
            algorithms=[ALGORITHM],
            options={"require": ["exp", "sub"]},
        )
        return UUID(payload["sub"])


# --- the driven adapter for the PasswordHasher port
class PwdlibPasswordHasher:
    def __init__(self) -> None:
        self._hash = PasswordHash.recommended()
        self._dummy = self._hash.hash("not-a-real-password")

    async def hash(self, password: str) -> str:
        return await asyncio.to_thread(self._hash.hash, password)

    async def verify(self, password: str, hashed: str | None) -> bool:
        # Always run one verification, against a dummy hash when there is no user.
        valid = await asyncio.to_thread(self._hash.verify, password, hashed or self._dummy)
        return valid and hashed is not None
```

Argon2 is slow on purpose and pwdlib is synchronous, so the adapter runs it in a thread and the port is `async`.

## Login and the current user

```python
# --- shop_core/use_cases/authenticate.py
@dataclass(frozen=True, slots=True)
class AuthenticateRequest:
    email: str
    password: str = field(repr=False)  # keeps it out of logs and tracebacks


class Authenticate:
    def __init__(self, uow: UnitOfWork, hasher: PasswordHasher) -> None:
        self._uow = uow
        self._hasher = hasher

    async def execute(self, request: AuthenticateRequest) -> UUID:
        async with self._uow:
            credentials = await self._uow.users.find_credentials(request.email)  # None for an unknown user
        hashed = credentials.hashed_password if credentials else None
        if not await self._hasher.verify(request.password, hashed) or credentials is None:
            raise InvalidCredentialsError  # one error for both cases
        return credentials.user_id


# --- shop_server/http/auth.py
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)], state: ApiStateDependency, use_case: GetUserDependency
) -> User:
    try:
        return await use_case.execute(GetUserRequest(state.tokens.subject(token)))
    except (InvalidTokenError, ValueError, UserNotFoundError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        ) from None


CurrentUser = Annotated[User, Depends(get_current_user)]


@auth.post("/auth/token")
async def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()], state: ApiStateDependency, use_case: AuthenticateDependency
) -> Token:
    user_id = await use_case.execute(AuthenticateRequest(email=form.username, password=form.password))
    return Token(access_token=state.tokens.issue(user_id))
```

- `Token` is a Pydantic model with `access_token: str` and `token_type: str = "bearer"`. The `tokenUrl` given to
  `OAuth2PasswordBearer` must be the login route's full path.
- `InvalidCredentialsError` is a `ShopError` with a row in the HTTP error table:
  `(InvalidCredentialsError, 401, "incorrect username or password")`. The error handler adds the header for that
  status: `headers = {"WWW-Authenticate": "Bearer"} if status == 401 else None`, passed to `JSONResponse`.
- `find_credentials` is one more method on the `UserRepository` port. It returns a frozen `Credentials(user_id,
  hashed_password)`, so the hash never rides on the `User` entity.
- `GetUser` raises `UserNotFoundError` for a missing or inactive user, so a token for a deleted account is
  rejected. A bad token is a transport failure, which is why this one place raises `HTTPException` directly.
- A protected handler takes `user: CurrentUser`. That proves who is calling, not what they may touch: the use case
  compares `user.id` with the owner of the object and raises a domain error that maps to 403.
- Registration is a use case that calls `await hasher.hash(password)` and stores only the hash. A duplicate email
  is `EmailAlreadyExistsError`, mapped to a fixed 409 message.

## What to test

A valid login, a wrong password, an unknown user, a missing header, a malformed token, an expired token, a token
signed with `alg=none`, a token signed with another key, a token with no `exp`, a `sub` that is not a user ID, and
a token for a deleted user. All but the first must return 401 with `WWW-Authenticate: Bearer`. Issue the expired
token from a `TokenCodec` whose clock is fixed in the past. The login form is posted with `data=`, not `json=`.
