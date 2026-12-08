from app.services.repository import Repository

def write_audit(actor_profile_id: str, action: str, entity_type: str,
                entity_id: str | None = None, before_data: dict | None = None,
                after_data: dict | None = None, reason: str | None = None) -> None:
    Repository("audit_logs").insert({
        "actor_profile_id": actor_profile_id,
        "action": action,
        "entity_type": entity_type,
        "entity_id": entity_id,
        "before_data": before_data,
        "after_data": after_data,
        "reason": reason,
    })
