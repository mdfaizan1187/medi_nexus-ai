from typing import Any
from app.db.supabase import get_supabase_client

class Repository:
    def __init__(self, table: str):
        self.table = table

    def list(self, filters: dict[str, Any] | None = None, limit: int = 500):
        query = get_supabase_client().table(self.table).select("*").limit(limit)
        for key, value in (filters or {}).items():
            query = query.eq(key, value)
        return query.execute().data or []

    def get(self, record_id: str):
        rows = get_supabase_client().table(self.table).select("*").eq("id", record_id).limit(1).execute().data
        return rows[0] if rows else None

    def insert(self, payload: dict[str, Any]):
        return get_supabase_client().table(self.table).insert(payload).execute().data

    def update(self, record_id: str, payload: dict[str, Any]):
        return get_supabase_client().table(self.table).update(payload).eq("id", record_id).execute().data
