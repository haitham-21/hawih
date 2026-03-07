from __future__ import annotations

import logging
from typing import Awaitable, Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.security import decode_token

logger = logging.getLogger(__name__)


class TenantContextMiddleware(BaseHTTPMiddleware):
    """
    Extracts tenant ID from validated JWT claims and runs
    `SET LOCAL app.current_tenant_id = '...'` within the request's DB session.
    """

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        
        # Determine tenant_id from Authorization header if present
        tenant_id: str | None = None
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.removeprefix("Bearer ")
            try:
                claims = decode_token(token)
                tenant_id = claims.get("store_id")
            except Exception:
                # Token validation is handled securely by Depends(get_current_user)
                # We just ignore parsing failures here.
                pass

        if tenant_id:
            logger.debug(f"Setting RLS tenant_id to {tenant_id}")
            # To inject this globally into the session, we use our session factory
            # Since dependencies yield sessions, we can attach it to request.state over injecting it
            # But the simplest way is just adding it to the request state and letting
            # the Dependency (`get_tenant_context`) do the `SET LOCAL`
            request.state.tenant_id = tenant_id

        response = await call_next(request)
        return response
