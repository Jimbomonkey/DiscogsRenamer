from enum import Enum, auto
from dataclasses import dataclass


class AuthStatus(Enum):
    AUTHENTICATED = auto()
    UNAUTHENTICATED = auto()
    REJECTED = auto()
    UNREACHABLE = auto()


@dataclass
class AuthenticationResult:
    status: AuthStatus
    username: str | None
    message: str
