import os
import jwt
import azure.functions as func
from jwt import PyJWKClient

TENANT_ID = os.getenv("TENANT_ID")
API_CLIENT_ID = os.getenv("API_CLIENT_ID")
LOGIC_APP_OBJECT_ID = os.getenv("LOGIC_APP_OBJECT_ID")

AUDIENCE = f"api://{API_CLIENT_ID}"

ISSUERS = [
    f"https://sts.windows.net/{TENANT_ID}/",
    f"https://login.microsoftonline.com/{TENANT_ID}/v2.0"
]

JWKS_URL = (
    f"https://login.microsoftonline.com/{TENANT_ID}"
    "/discovery/keys"
)

jwks_client = PyJWKClient(JWKS_URL) if TENANT_ID else None


def authorize(
    req: func.HttpRequest,
    required_roles: list,
    allowed_object_id: str = None
):
    auth_header = req.headers.get("Authorization", "")

    if not auth_header.startswith("Bearer "):
        return None, func.HttpResponse(
            "Missing Bearer access token.",
            status_code=401
        )

    if not TENANT_ID or not API_CLIENT_ID or not jwks_client:
        return None, func.HttpResponse(
            "Authentication configuration is missing.",
            status_code=500
        )

    token = auth_header.split(" ", 1)[1]

    try:
        signing_key = jwks_client.get_signing_key_from_jwt(token)

        claims = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            audience=AUDIENCE,
            issuer=ISSUERS,
            options={"require": ["exp", "iss", "aud", "tid"]}
        )

        if claims.get("tid") != TENANT_ID:
            return None, func.HttpResponse(
                "Invalid tenant.",
                status_code=401
            )

        # Logic App managed identity authorization
        
        if allowed_object_id:
            if claims.get("scp"):
                return None, func.HttpResponse(
                    "Application token required.",
                    status_code=403
                )

            if claims.get("oid") != allowed_object_id:
                return None, func.HttpResponse(
                    "Unauthorized application identity.",
                    status_code=403
                )

            return claims, None

        # Existing Student/Admin authorization

        user_roles = claims.get("roles", [])
        scopes = claims.get("scp", "").split()

        if scopes:
            if "access_as_user" not in scopes:
                return None, func.HttpResponse(
                    "Required API scope is missing.",
                    status_code=403
                )
        else:
            if not user_roles:
                return None, func.HttpResponse(
                    "Application role is missing.",
                    status_code=403
                )

        if not any(role in user_roles for role in required_roles):
            return None, func.HttpResponse(
                "You do not have permission to perform this operation.",
                status_code=403
            )

        return claims, None

    except jwt.PyJWTError:
        return None, func.HttpResponse(
            "Invalid or expired access token.",
            status_code=401
        )

    except Exception:
        return None, func.HttpResponse(
            "Token validation failed.",
            status_code=401
        )
