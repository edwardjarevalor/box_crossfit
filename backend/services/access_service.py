from flask import g

from backend.app.extensions import db
from backend.models.audit_log_json import AuditLogJson
from backend.models.boxes import Box
from backend.models.user_profiles import UserProfile
from backend.models.users import User
from backend.utils.auth_utils import (
    create_access_token,
    has_module_permission,
    is_box_active,
    resolve_module_key,
    revoke_token,
    verify_password,
)


ROLE_NAVIGATION = {
    "root": {
        "view": "root",
        "modules": [
            "platform_admin",
            "box_manager",
        ],
    },
    "admin": {
        "view": "admin",
        "modules": [
            "core_platform",
            "box_manager",
            "athlete_hub",
            "coach_center",
            "class_scheduler",
            "booking_attendance",
            "membership_engine",
            "billing_system",
            "training_studio",
            "performance_tracker",
            "audit_compliance",
            "notifications",
            "discount_manager",
            "planning_engine",
            "system_catalogs",
            "system_settings",
        ],
    },
    "coach": {
        "view": "coach",
        "modules": [
            "core_platform",
            "coach_dashboard",
            "my_classes",
            "class_tools",
            "athlete_insights",
            "attendance_control",
            "class_scheduler",
            "training_studio",
            "performance_tracker",
            "system_catalogs",
            "training_library",
            "notifications",
        ],
    },
    "atleta": {
        "view": "athlete",
        "modules": [
            "core_platform",
            "athlete_home",
            "class_booking",
            "my_membership",
            "billing_system",
            "my_performance",
            "my_health",
            "notifications",
            "my_profile",
        ],
    },
}


class AccessService:

    @staticmethod
    def _audit_session_event(user, action_type, payload=None):
        """Registra eventos de sesion sin interrumpir el flujo principal."""
        try:
            entry = AuditLogJson(
                table_name="users",
                record_id=user.id_user,
                action_type=action_type,
                changed_by=user.id_user,
                id_box=user.id_box,
                json_old=None,
                json_new=payload or {},
            )
            db.session.add(entry)
            db.session.commit()
        except Exception:
            db.session.rollback()

    @staticmethod
    def _role_name(user):
        return (user.role.name if user.role else "").strip().lower()

    @staticmethod
    def _box_name(id_box):
        if id_box is None:
            return None
        box = Box.query.get(id_box)
        return box.name if box else None

    @staticmethod
    def _profile_for_user(id_user):
        profile = UserProfile.query.filter_by(id_user=id_user).first()
        if not profile:
            return None

        return {
            "id_profile": profile.id_profile,
            "id_user": profile.id_user,
            "id_athlete": profile.id_athlete,
            "id_coach": profile.id_coach,
        }

    @staticmethod
    def _navigation_for_role(role_name):
        return ROLE_NAVIGATION.get(role_name, {"view": "unknown", "modules": []})

    @staticmethod
    def login(data):
        if not data:
            raise ValueError("Se requiere un JSON con credenciales")

        username = (data.get("username") or "").strip()
        password = data.get("password")

        if not username or not password:
            raise ValueError("username y password son requeridos")

        user = User.query.filter_by(username=username).first()
        if not user:
            raise ValueError("Credenciales inválidas")

        if not verify_password(user.password, password):
            raise ValueError("Credenciales inválidas")

        if user.is_active is False:
            raise PermissionError("Acceso denegado: el usuario está suspendido")

        if not is_box_active(user.id_box):
            raise PermissionError("Acceso denegado: el box del usuario está inactivo")

        role_name = AccessService._role_name(user)
        token = create_access_token(user)

        AccessService._audit_session_event(
            user,
            "LOGIN",
            {
                "username": user.username,
                "role": role_name,
            },
        )

        return {
            "token": token,
            "token_type": "Bearer",
            "role": role_name,
            "navigation": AccessService._navigation_for_role(role_name),
            "user": {
                "id_user": user.id_user,
                "username": user.username,
                "email": user.email,
                "id_role": user.id_role,
                "id_box": user.id_box,
                "box_name": AccessService._box_name(user.id_box),
            },
            "profile": AccessService._profile_for_user(user.id_user),
        }

    @staticmethod
    def logout():
        user = g.current_user
        token = g.current_token
        revoke_token(token)
        AccessService._audit_session_event(
            user,
            "LOGOUT",
            {
                "username": user.username,
            },
        )

    @staticmethod
    def me():
        user = g.current_user
        role_name = AccessService._role_name(user)

        return {
            "user": {
                "id_user": user.id_user,
                "username": user.username,
                "email": user.email,
                "id_role": user.id_role,
                "id_box": user.id_box,
                "box_name": AccessService._box_name(user.id_box),
            },
            "role": role_name,
            "navigation": AccessService._navigation_for_role(role_name),
            "profile": AccessService._profile_for_user(user.id_user),
        }

    @staticmethod
    def can_access(module_key, action="read"):
        if not module_key:
            raise ValueError("module es requerido")

        if action not in {"read", "write"}:
            raise ValueError("action debe ser read o write")

        role_name = g.current_role
        return has_module_permission(role_name, resolve_module_key(module_key), action)

    @staticmethod
    def navigation():
        role_name = g.current_role
        return AccessService._navigation_for_role(role_name)

    @staticmethod
    def permissions_summary():
        role_name = g.current_role
        actions = {
            "core_platform": {
                "read": AccessService.can_access("core_platform", "read"),
                "write": AccessService.can_access("core_platform", "write"),
            },
            "box_manager": {
                "read": AccessService.can_access("box_manager", "read"),
                "write": AccessService.can_access("box_manager", "write"),
            },
            "platform_admin": {
                "read": AccessService.can_access("platform_admin", "read"),
                "write": AccessService.can_access("platform_admin", "write"),
            },
            "athlete_hub": {
                "read": AccessService.can_access("athlete_hub", "read"),
                "write": AccessService.can_access("athlete_hub", "write"),
            },
            "coach_center": {
                "read": AccessService.can_access("coach_center", "read"),
                "write": AccessService.can_access("coach_center", "write"),
            },
            "class_scheduler": {
                "read": AccessService.can_access("class_scheduler", "read"),
                "write": AccessService.can_access("class_scheduler", "write"),
            },
            "booking_attendance": {
                "read": AccessService.can_access("booking_attendance", "read"),
                "write": AccessService.can_access("booking_attendance", "write"),
            },
            "membership_engine": {
                "read": AccessService.can_access("membership_engine", "read"),
                "write": AccessService.can_access("membership_engine", "write"),
            },
            "billing_system": {
                "read": AccessService.can_access("billing_system", "read"),
                "write": AccessService.can_access("billing_system", "write"),
            },
            "training_studio": {
                "read": AccessService.can_access("training_studio", "read"),
                "write": AccessService.can_access("training_studio", "write"),
            },
            "performance_tracker": {
                "read": AccessService.can_access("performance_tracker", "read"),
                "write": AccessService.can_access("performance_tracker", "write"),
            },
            "notifications": {
                "read": AccessService.can_access("notifications", "read"),
                "write": AccessService.can_access("notifications", "write"),
            },
            "system_catalogs": {
                "read": AccessService.can_access("system_catalogs", "read"),
                "write": AccessService.can_access("system_catalogs", "write"),
            },
            "system_settings": {
                "read": AccessService.can_access("system_settings", "read"),
                "write": AccessService.can_access("system_settings", "write"),
            },
        }

        return {
            "role": role_name,
            "permissions": actions,
        }
