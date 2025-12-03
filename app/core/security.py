import time
from typing import Any, Dict, Optional

import httpx
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import jwk, jwt
from jose.utils import base64url_decode

from app.core.config import get_settings

security_scheme = HTTPBearer(auto_error=False)

_jwks_cache: Dict[str, Any] = {"keys": None, "fetched_at": 0}


def _get_jwks() -> Optional[Dict[str, Any]]:
    settings = get_settings()
    if not settings.cognito_jwks_url:
        return None

    # simple cache to avoid refetching on every request
    now = time.time()
    if _jwks_cache["keys"] and now - _jwks_cache["fetched_at"] < 300:
        return _jwks_cache["keys"]

    resp = httpx.get(settings.cognito_jwks_url, timeout=5.0)
    resp.raise_for_status()
    _jwks_cache["keys"] = resp.json()
    _jwks_cache["fetched_at"] = now
    return _jwks_cache["keys"]


def _verify_cognito_token(token: str) -> Dict[str, Any]:
    settings = get_settings()
    if not settings.cognito_jwks_url or not settings.cognito_audience:
        # In local/dev, accept token as opaque username
        return {"sub": token or "local-user", "aud": "local"}

    jwks = _get_jwks()
    if not jwks:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Unable to fetch JWKS"
        )
    unverified_header = jwt.get_unverified_header(token)
    kid = unverified_header.get("kid")
    key = next((k for k in jwks["keys"] if k["kid"] == kid), None)
    if key is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Public key not found"
        )

    public_key = jwk.construct(key)
    message, encoded_sig = token.rsplit(".", 1)
    decoded_sig = base64url_decode(encoded_sig.encode())
    if not public_key.verify(message.encode(), decoded_sig):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Signature verification failed"
        )

    claims = jwt.get_unverified_claims(token)
    if claims.get("aud") != settings.cognito_audience:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid audience"
        )
    return claims


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security_scheme),
) -> str:
    if credentials is None or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing token"
        )
    claims = _verify_cognito_token(credentials.credentials)
    return claims.get("sub", "unknown-user")
