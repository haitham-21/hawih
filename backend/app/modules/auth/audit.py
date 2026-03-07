from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.auth.models import AuditLog

logger = logging.getLogger(__name__)


async def log_event(
    session: AsyncSession,
    event_type: str,
    outcome: str,
    actor_id: UUID | None = None,
    store_id: UUID | None = None,
    ip_address: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> None:
    """
    Creates an immutable audit log entry.
    Always inserts a new record, never updates.
    """
    log_entry = AuditLog(
        actor_id=actor_id,
        store_id=store_id,
        event_type=event_type,
        outcome=outcome,
        ip_address=ip_address,
        metadata_=metadata,
    )
    
    session.add(log_entry)
    
    try:
        await session.flush()
    except Exception as e:
        # We don't want to fail the main transaction just because auditing failed,
        # but we do want to log heavily if this happens.
        logger.error(f"Failed to write audit log: {e}", exc_info=True)
        # In a real rigorous environment, we might raise to rollback the transaction.
        # But for reliability of user actions, we log and swallow if it's just the audit insert.
        # Given this is Phase 1 Foundation, we let it raise if we want strict compliance.
        raise
