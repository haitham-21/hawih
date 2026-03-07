from __future__ import annotations

import logging
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.redis import get_redis
from app.core.security import decode_token
from app.modules.auth.models import User

logger = logging.getLogger(__name__)

security = HTTPBearer()

# Dependency typing
SessionDep = Annotated[AsyncSession, Depends(get_db)]
TokenDep = Annotated[HTTPAuthorizationCredentials, Depends(security)]


async def get_current_user(
    token: TokenDep,
    session: SessionDep,
) -> User:
    """Verifies access token, checks blocklist, and looks up user."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = decode_token(token.credentials)
        user_id: str | None = payload.get("sub")
        jti: str | None = payload.get("jti")
        if user_id is None or jti is None:
            raise credentials_exception
    except Exception:
        raise credentials_exception

    # Check Redis blocklist (T031)
    redis_client = await get_redis()
    is_blocked = await redis_client.exists(f"blocklist:{jti}")
    if is_blocked:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has been revoked",
        )

    # In a full implementation, we lookup the user in the database here
    # For scaffolding, we yield a mock user object representing the identity
    # (To be filled in during US1 / US2 execution)
    user = await session.get(User, user_id)
    if not user:
        raise credentials_exception
        
    if user.account_status == "suspended":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account suspended")

    return user


async def get_tenant_context(
    request: Request,
    session: SessionDep,
) -> None:
    """Enforces PostgreSQL Row-Level Security by setting app.current_tenant_id."""
    tenant_id = getattr(request.state, "tenant_id", None)
    if tenant_id:
        # Prevent SQL injection by validating uuid format or passing as param
        await session.execute(text("SET LOCAL app.current_tenant_id = :tenant_id"), {"tenant_id": tenant_id})


def require_role(*roles: str):  # type: ignore[no-untyped-def]
    """Role-Based Access Control dependency."""
    
    async def role_checker(
        user: Annotated[User, Depends(get_current_user)],
        request: Request,
    ) -> User:
        # Implementation to check if user has ONE OF the required roles for the current store
        # Extract store_id from request path/state and compare with user_store_roles
        # Raised 403 Forbidden if no match
        pass
        
    return role_checker
