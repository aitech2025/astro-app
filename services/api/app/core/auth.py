"""OIDC JWT verification. No development identity headers or client-supplied user IDs."""
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import User, Workspace
from app.db.session import get_db

bearer = HTTPBearer(auto_error=False)

@dataclass(frozen=True)
class AccountContext:
    user: User
    workspace: Workspace

@lru_cache(maxsize=1)
def _jwks_client() -> PyJWKClient:
    if not settings.auth_jwks_url:
        raise RuntimeError("OIDC authentication is not configured.")
    return PyJWKClient(settings.auth_jwks_url, cache_keys=True)

def verify_access_token(token: str) -> dict[str, Any]:
    if not all((settings.auth_issuer, settings.auth_audience, settings.auth_jwks_url)):
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Authentication is not configured.")
    try:
        signing_key = _jwks_client().get_signing_key_from_jwt(token)
        claims = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=settings.auth_issuer,
            audience=settings.auth_audience,
            options={"require": ["exp", "iat", "sub", "iss", "aud"]},
        )
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired access token.") from exc
    if claims.get("email_verified") is not True:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="A verified email address is required.")
    if not claims.get("email") or not claims.get("sub"):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token is missing required identity claims.")
    return claims

def get_current_account(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> AccountContext:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Sign in is required.", headers={"WWW-Authenticate": "Bearer"})
    claims = verify_access_token(credentials.credentials)
    subject = str(claims["sub"])
    email = str(claims["email"]).strip().lower()
    display_name = claims.get("name") or claims.get("given_name")
    user = db.scalar(select(User).where(User.auth_subject == subject))
    if user is None:
        # Never silently bind a new identity to an existing email account.
        existing_email = db.scalar(select(User).where(User.email == email))
        if existing_email is not None:
            raise HTTPException(status_code=409, detail="This email is already linked to another sign-in identity. Contact support.")
        user = User(auth_subject=subject, email=email, display_name=display_name)
        db.add(user)
        db.flush()
        workspace = Workspace(owner_user_id=user.id, name=(display_name or "My Astro")[:120])
        db.add(workspace)
        db.commit()
        db.refresh(user)
        db.refresh(workspace)
        return AccountContext(user=user, workspace=workspace)
    if user.status != "active":
        raise HTTPException(status_code=403, detail="This account is not active.")
    workspace = db.scalar(select(Workspace).where(Workspace.owner_user_id == user.id))
    if workspace is None:
        workspace = Workspace(owner_user_id=user.id, name=(user.display_name or "My Astro")[:120])
        db.add(workspace)
        db.commit()
        db.refresh(workspace)
    return AccountContext(user=user, workspace=workspace)
