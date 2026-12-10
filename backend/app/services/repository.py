
from __future__ import annotations

from typing import Any

from app.db.supabase import get_supabase_client


class Repository:
    """Small reusable data-access layer for Supabase tables."""

    def __init__(self, table: str):
        if not table or not table.strip():
            raise ValueError("Table name cannot be empty")

        self.table = table

    def _table_query(self):
        """Create a query for the configured table."""
        return get_supabase_client().table(self.table)

    def list(
        self,
        filters: dict[str, Any] | None = None,
        limit: int | None = None,
        order_by: str | None = None,
        descending: bool = False,
        page_size: int = 500,
    ) -> list[dict[str, Any]]:
        """Fetch filtered records in bounded pages.

        ``limit`` remains available for intentionally bounded queries. When it
        is omitted, all matching rows are fetched page-by-page so Supabase's
        server-side row cap cannot silently truncate network totals.
        """
        if limit is not None and (
            not isinstance(limit, int) or isinstance(limit, bool) or limit < 1
        ):
            raise ValueError("Limit must be a positive integer")
        if not isinstance(page_size, int) or isinstance(page_size, bool) or page_size < 1:
            raise ValueError("Page size must be a positive integer")

        rows: list[dict[str, Any]] = []
        offset = 0

        while limit is None or offset < limit:
            current_size = page_size if limit is None else min(page_size, limit - offset)
            query = self._table_query().select("*")

            for key, value in (filters or {}).items():
                query = query.eq(key, value)

            if order_by:
                query = query.order(order_by, desc=descending)
                if order_by != "id":
                    query = query.order("id")
            else:
                # Stable ordering prevents page boundaries from shifting
                # arbitrarily between offset-based page requests.
                query = query.order("id")

            response = query.range(offset, offset + current_size - 1).execute()
            page = response.data or []
            rows.extend(page)

            if len(page) < current_size:
                break
            offset += len(page)

        return rows

    def get(self, record_id: str) -> dict[str, Any] | None:
        """Fetch one record using its ID."""
        response = (
            self._table_query()
            .select("*")
            .eq("id", record_id)
            .limit(1)
            .execute()
        )

        rows = response.data or []
        return rows[0] if rows else None

    def insert(self, payload: dict[str, Any]) -> list[dict[str, Any]]:
        """Insert a record and return the database response."""
        response = self._table_query().insert(payload).execute()
        return response.data or []

    def update(
        self,
        record_id: str,
        payload: dict[str, Any],
    ) -> list[dict[str, Any]]:
        """Update a record using its ID."""
        response = (
            self._table_query()
            .update(payload)
            .eq("id", record_id)
            .execute()
        )

        return response.data or []
