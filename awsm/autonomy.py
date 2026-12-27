"""Chapter 2: authority is scoped to an operation, a resource, and a time."""

from dataclasses import dataclass


# --8<-- [start:permit]
@dataclass(frozen=True)
class Permit:
    task_id: str
    operation: str              # for example "deliver" or "read_label"
    resources: frozenset[str]   # the bays or cabinets this permit covers
    expires_at_ms: int
    issuer: str


def check_permit(permit: Permit | None, *, task_id: str, operation: str,
                 resource: str, now_ms: int) -> tuple[bool, str]:
    if permit is None:
        return False, "no_permit"
    if permit.task_id != task_id:
        return False, "wrong_task"
    if operation != permit.operation:
        return False, "operation_not_granted"
    if resource not in permit.resources:
        return False, "resource_not_granted"
    if now_ms >= permit.expires_at_ms:
        return False, "expired"
    return True, "authorized_for_local_checks"
# --8<-- [end:permit]
