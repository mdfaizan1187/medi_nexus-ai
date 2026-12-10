
from typing import Any

from app.services.repository import Repository


def validate_audit_event(
    actor_profile_id: str,
    action: str,
    entity_type: str,
) -> None:
    """Validate required audit event information."""
    if not actor_profile_id.strip():
        raise ValueError("Actor profile ID is required")

    if not action.strip():
        raise ValueError("Audit action is required")

    if not entity_type.strip():
        raise ValueError("Entity type is required")


def build_audit_record(
    actor_profile_id: str,
    action: str,
    entity_type: str,
    entity_id: str | None = None,
    before_data: dict[str, Any] | None = None,
    after_data: dict[str, Any] | None = None,
    reason: str | None = None,
) -> dict[str, Any]:
    """Build a consistent audit record."""
    return {
        "actor_profile_id": actor_profile_id,
        "action": action,
        "entity_type": entity_type,
        "entity_id": entity_id,
        "before_data": before_data,
        "after_data": after_data,
        "reason": reason,
    }


def write_audit(
    actor_profile_id: str,
    action: str,
    entity_type: str,
    entity_id: str | None = None,
    before_data: dict[str, Any] | None = None,
    after_data: dict[str, Any] | None = None,
    reason: str | None = None,
) -> None:
    """Persist an audit event."""
    validate_audit_event(actor_profile_id, action, entity_type)

    record = build_audit_record(
        actor_profile_id=actor_profile_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        before_data=before_data,
        after_data=after_data,
        reason=reason,
    )

    Repository("audit_logs").insert(record)
