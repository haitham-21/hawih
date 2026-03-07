from __future__ import annotations

import re
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ── Shared Envelope ────────────────────────────────────────────────────────
class ErrorDetail(BaseModel):
    code: str
    message: str
    details: dict[str, Any] | list[Any] | None = None


class ErrorResponse(BaseModel):
    error: ErrorDetail


# ── Registration ───────────────────────────────────────────────────────────
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    store_slug: str = Field(min_length=3, max_length=40)

    # Slug must be lowercase alphanumeric with hyphens
    # and cannot start or end with a hyphen.
    _slug_regex = re.compile(r"^[a-z0-9](-?[a-z0-9])*$")

    @classmethod
    def validate_slug(cls, v: str) -> str:
        if not cls._slug_regex.match(v):
            raise ValueError("Slug must be lowercase alphanumeric and hyphens only")
        return v


class VerificationRequest(BaseModel):
    token: str


class ResendVerificationRequest(BaseModel):
    email: EmailStr


# ── 2FA Setup ──────────────────────────────────────────────────────────────
class TotpSetupResponse(BaseModel):
    totp_uri: str
    backup_codes: list[str]


class TotpVerifyRequest(BaseModel):
    totp_code: str = Field(min_length=6, max_length=6)


class LoginSuccessResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    store: StoreDetail | None = None


# ── Login ──────────────────────────────────────────────────────────────────
class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    totp_code: str = Field(min_length=6, max_length=6)


class RefreshRequest(BaseModel):
    refresh_token: str


# ── Recovery ───────────────────────────────────────────────────────────────
class RecoverRequest(BaseModel):
    email: EmailStr


class RecoverConfirmRequest(BaseModel):
    token: str


class RecoverConfirmResponse(BaseModel):
    setup_token: str  # Short-lived token to access 2FA setup


# ── Stores ─────────────────────────────────────────────────────────────────
class StoreDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    name: str
    status: str
    slug_locked: bool
    currency: str
    language: str


class CheckSlugRequest(BaseModel):
    slug: str = Field(min_length=3, max_length=40)


class CheckSlugResponse(BaseModel):
    slug: str
    available: bool


class InviteMemberRequest(BaseModel):
    email: EmailStr
    role: str


class InviteMemberResponse(BaseModel):
    invitation_id: UUID
    status: str = "pending"


class AcceptInvitationResponse(BaseModel):
    store: StoreDetail
    role: str
