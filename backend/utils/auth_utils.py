from functools import wraps

from flask import current_app, g, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from werkzeug.security import check_password_hash

from backend.models.box_status import BoxStatus
from backend.models.boxes import Box
from backend.models.users import User


REVOKED_TOKENS = set()

MODULE_ALIASES = {
    # Canonicos admin/core
    "users": "box_manager",
    "roles": "box_manager",
    "user_profiles": "box_manager",
    "boxes": "platform_admin",
    "box_status": "platform_admin",
    "athletes": "athlete_hub",
    "catalog_conditions": "athlete_hub",
    "coaches": "coach_center",
    "classes": "class_scheduler",
    "schedules": "class_scheduler",
    "reservations": "booking_attendance",
    "attendance": "booking_attendance",
    "memberships": "membership_engine",
    "payments": "billing_system",
    "payment_methods": "billing_system",
    "payment_discounts": "discount_manager",
    "invoices": "billing_system",
    "status_invoices": "billing_system",
    "status_payments": "billing_system",
    "discounts": "discount_manager",
    "exercise_categories": "training_studio",
    "exercise_types": "training_studio",
    "movement_pattern": "training_studio",
    "progression_levels": "training_studio",
    "wod_types": "training_studio",
    "exercises": "training_studio",
    "wods": "training_studio",
    "wod_exercises": "training_studio",
    "warmups": "training_studio",
    "warmup_exercises": "training_studio",
    "strengths": "training_studio",
    "strength_exercises": "training_studio",
    "skills": "training_studio",
    "skill_exercises": "training_studio",
    "complementary": "training_studio",
    "complementary_exercises": "training_studio",
    "cooldowns": "training_studio",
    "cooldown_exercises": "training_studio",
    "class_sessions": "training_studio",
    "planning_control": "planning_engine",
    "body_measurements": "performance_tracker",
    "pr_types": "performance_tracker",
    "personal_records": "performance_tracker",
    "notifications_config": "system_settings",
    "notifications_log": "notifications",
    "audit_log_json": "audit_compliance",
    # Canonicos coach/athlete de vista
    "coach_dashboard": "coach_dashboard",
    "my_classes": "my_classes",
    "class_tools": "class_tools",
    "athlete_insights": "athlete_insights",
    "attendance_control": "attendance_control",
    "training_library": "training_library",
    "athlete_home": "athlete_home",
    "class_booking": "class_booking",
    "my_membership": "my_membership",
    "my_performance": "my_performance",
    "my_health": "my_health",
    "my_profile": "my_profile",
}

# Modulos que el comodin "*" NUNCA otorga; deben listarse explicitamente por rol.
# platform_admin (gestion de boxes) es exclusivo del rol root.
RESTRICTED_MODULES = {"platform_admin"}

ROOT_ROLE_NAME = "root"
ADMIN_ROLE_NAMES = {"admin"}

ROLE_MODULE_PERMISSIONS = {
    "root": {
        "platform_admin": {"read", "write"},
        "box_manager": {"read", "write"},
    },
    "admin": {
        "*": {"read", "write"},
    },
    "coach": {
        "core_platform": {"read", "write"},
        "coach_dashboard": {"read"},
        "coach_center": {"read"},
        "athlete_hub": {"read"},
        "class_scheduler": {"read"},
        "booking_attendance": {"read", "write"},
        "my_classes": {"read", "write"},
        "attendance_control": {"read", "write"},
        "class_tools": {"read", "write"},
        "training_studio": {"read"},
        "planning_engine": {"read"},
        "training_library": {"read"},
        "athlete_insights": {"read"},
        "performance_tracker": {"read"},
        "notifications": {"read"},
        "system_catalogs": {"read"},
    },
    "atleta": {
        "core_platform": {"read", "write"},
        "athlete_home": {"read"},
        "class_booking": {"read", "write"},
        "booking_attendance": {"read", "write"},
        "my_membership": {"read"},
        "billing_system": {"read", "write"},
        "payments": {"read", "write"},
        "my_performance": {"read"},
        "performance_tracker": {"read"},
        "my_health": {"read"},
        "notifications": {"read"},
        "my_profile": {"read", "write"},
    },
}


def _serializer():
    secret = current_app.config.get("SECRET_KEY")
    if not secret:
        raise RuntimeError("SECRET_KEY no configurado")

    return URLSafeTimedSerializer(secret_key=secret, salt="auth-token")


def create_access_token(user):
    payload = {
        "id_user": user.id_user,
        "username": user.username,
        "role": user.role.name.lower() if user.role else "",
    }
    return _serializer().dumps(payload)


def decode_access_token(token, max_age_seconds=None):
    if max_age_seconds is None:
        max_age_seconds = current_app.config.get("ACCESS_TOKEN_MAX_AGE_SECONDS", 3600)
    return _serializer().loads(token, max_age=max_age_seconds)


def revoke_token(token):
    REVOKED_TOKENS.add(token)


def is_token_revoked(token):
    return token in REVOKED_TOKENS


def verify_password(stored_password, incoming_password):
    if stored_password is None:
        return False

    if stored_password.startswith("pbkdf2:") or stored_password.startswith("scrypt:"):
        return check_password_hash(stored_password, incoming_password)

    return stored_password == incoming_password


def is_box_active(id_box):
    if id_box is None:
        # Usuario root: no pertenece a ningun box
        return True

    box = Box.query.get(id_box)
    if not box:
        return False

    if box.id_status is None:
        return True

    box_status = BoxStatus.query.get(box.id_status)
    if not box_status:
        return False

    status_text = (box_status.description or "").strip().lower()
    return status_text == "activo"


def _extract_bearer_token():
    auth_header = request.headers.get("Authorization", "")
    prefix = "Bearer "
    if not auth_header.startswith(prefix):
        cookie_token = request.cookies.get("access_token", "").strip()
        return cookie_token or None
    return auth_header[len(prefix):].strip()


def resolve_module_key(module_key):
    key = (module_key or "").strip().lower()
    return MODULE_ALIASES.get(key, key)


def has_module_permission(role_name, module_key, action):
    resolved_module = resolve_module_key(module_key)
    permissions = ROLE_MODULE_PERMISSIONS.get((role_name or "").lower(), {})

    module_actions = permissions.get(resolved_module, set())
    if action in module_actions:
        return True

    if resolved_module in RESTRICTED_MODULES:
        return False

    wildcard_actions = permissions.get("*", set())
    return action in wildcard_actions


def auth_required(allowed_roles=None):
    allowed = {role.lower() for role in (allowed_roles or [])}

    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            token = _extract_bearer_token()
            if not token:
                return {"error": "Token requerido"}, 401

            if is_token_revoked(token):
                return {"error": "Token revocado"}, 401

            try:
                payload = decode_access_token(token)
            except SignatureExpired:
                return {"error": "Token expirado"}, 401
            except BadSignature:
                return {"error": "Token inválido"}, 401

            user = User.query.get(payload.get("id_user"))
            if not user:
                return {"error": "Usuario no encontrado"}, 401

            role_name = (user.role.name if user.role else "").lower()
            if allowed and role_name not in allowed:
                return {"error": "Acceso denegado por rol"}, 403

            if user.is_active is False:
                return {"error": "Usuario suspendido: acceso bloqueado"}, 403

            if not is_box_active(user.id_box):
                return {"error": "Box inactivo: acceso bloqueado"}, 403

            g.current_user = user
            g.current_role = role_name
            g.current_token = token

            return view(*args, **kwargs)

        return wrapped

    return decorator


def module_access_required(module_key, action):
    if action not in {"read", "write"}:
        raise ValueError("action debe ser read o write")

    def decorator(view):
        @auth_required()
        @wraps(view)
        def wrapped(*args, **kwargs):
            role_name = g.current_role
            if not has_module_permission(role_name, module_key, action):
                return {
                    "error": "Acceso denegado por privilegios",
                    "module": module_key,
                    "required_action": action,
                }, 403

            return view(*args, **kwargs)

        return wrapped

    return decorator
