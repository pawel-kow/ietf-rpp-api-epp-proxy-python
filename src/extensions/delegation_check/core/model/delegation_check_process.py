from dataclasses import dataclass
from typing import Optional

FAILED = "failed"
PASSED = "passed"


@dataclass(kw_only=True)
class DelegationCheckProcess:
    """The delegation check of a domain name (docs/extensions/delegation-check-extension.md): the result of the most recent check, and
    the deadline at which the server deletes the domain name while the result is `failed`."""
    result: str
    deletion_deadline: Optional[str] = None
