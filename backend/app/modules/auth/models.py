from __future__ import annotations

import uuid


from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import INET, JSONB, UUID
from sqlalchemy.orm import RelationshipProperty, relationship

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    email_verified = Column(Boolean, default=False)
    account_status = Column(String(20), default="unverified")  # unverified, active, suspended
    totp_secret_enc = Column(Text, nullable=True)
    totp_enabled = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    user_store_roles: RelationshipProperty = relationship("UserStoreRole", back_populates="user")
    sessions: RelationshipProperty = relationship("Session", back_populates="user")
    backup_codes: RelationshipProperty = relationship("TotpBackupCode", back_populates="user")


class Store(Base):
    __tablename__ = "stores"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)
    slug = Column(String(40), unique=True, nullable=False, index=True)
    slug_locked = Column(Boolean, default=False)
    status = Column(String(30), default="provisioning")  # provisioning, active, provisioning_failed, suspended, cancelled
    provision_attempts = Column(Integer, default=0)
    currency = Column(String(3), default="SAR")
    language = Column(String(10), default="ar")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    roles: RelationshipProperty = relationship("UserStoreRole", back_populates="store")
    invitations: RelationshipProperty = relationship("StoreInvitation", back_populates="store")


class UserStoreRole(Base):
    __tablename__ = "user_store_roles"
    __table_args__ = (UniqueConstraint("user_id", "store_id", name="uq_user_store_roles"),)

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    store_id = Column(UUID(as_uuid=True), ForeignKey("stores.id"), nullable=False)
    role = Column(String(30), nullable=False)  # store_owner, store_admin, store_staff, agency_owner, agency_manager
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    revoked_at = Column(DateTime(timezone=True), nullable=True)

    user: RelationshipProperty = relationship("User", back_populates="user_store_roles")
    store: RelationshipProperty = relationship("Store", back_populates="roles")


class Session(Base):
    __tablename__ = "sessions"

    id = Column(UUID(as_uuid=True), primary_key=True)  # Matches refresh token JTI
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    store_id = Column(UUID(as_uuid=True), ForeignKey("stores.id"), nullable=True)
    refresh_token_hash = Column(String(255), nullable=False)
    is_revoked = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=False)
    last_used_at = Column(DateTime(timezone=True), nullable=True)

    user: RelationshipProperty = relationship("User", back_populates="sessions")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    actor_id = Column(UUID(as_uuid=True), nullable=True)
    store_id = Column(UUID(as_uuid=True), nullable=True)
    event_type = Column(String(60), nullable=False)  # login_success, login_failure, etc.
    outcome = Column(String(20), nullable=False)     # success, failure, blocked
    ip_address = Column(INET, nullable=True)
    metadata_ = Column("metadata", JSONB, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class StoreInvitation(Base):
    __tablename__ = "store_invitations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    store_id = Column(UUID(as_uuid=True), ForeignKey("stores.id"), nullable=False)
    inviter_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    invitee_email = Column(String(255), nullable=False)
    role = Column(String(30), nullable=False)
    token_hash = Column(String(255), nullable=False)
    status = Column(String(20), default="pending")  # pending, accepted, revoked, expired
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    store: RelationshipProperty = relationship("Store", back_populates="invitations")


class TotpBackupCode(Base):
    __tablename__ = "totp_backup_codes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    code_hash = Column(String(255), nullable=False)
    used_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user: RelationshipProperty = relationship("User", back_populates="backup_codes")


class EmailVerification(Base):
    __tablename__ = "email_verifications"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    token_hash = Column(String(255), nullable=False)
    purpose = Column(String(30), nullable=False)  # email_verification, totp_recovery
    expires_at = Column(DateTime(timezone=True), nullable=False)
    used_at = Column(DateTime(timezone=True), nullable=True)
    resend_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
