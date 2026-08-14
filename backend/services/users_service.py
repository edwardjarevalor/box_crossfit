from backend.models.boxes import Box
from backend.models.roles import Role
from backend.models.users import User
from backend.models.audit_log_json import AuditLogJson
from backend.app.extensions import db
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash

ROOT_ROLE_NAME = "root"
ADMIN_ROLE_NAME = "admin"


class UsersService:

    @staticmethod
    def _role_name(user):
        if not user or not user.role:
            return ""
        return user.role.name.strip().lower()

    @staticmethod
    def _resolve_role_name(id_role):
        role = Role.query.get(id_role)
        if not role:
            raise ValueError("id_role invalido")
        return role, role.name.strip().lower()

    @staticmethod
    def create_user(data, actor=None):
        if not data:
            raise ValueError("Se requiere un JSON con datos del usuario")

        required_fields = ["username", "password", "email", "id_role"]
        missing = [field for field in required_fields if field not in data or data[field] in (None, "")]
        if missing:
            raise ValueError(f"Faltan campos requeridos: {', '.join(missing)}")

        data = dict(data)
        _, target_role_name = UsersService._resolve_role_name(data["id_role"])
        actor_role_name = UsersService._role_name(actor)

        if actor_role_name == ROOT_ROLE_NAME:
            if target_role_name != ADMIN_ROLE_NAME:
                raise PermissionError("Root solo puede crear usuarios administrador")
            if not data.get("id_box"):
                raise ValueError("id_box es requerido para crear un administrador de box")
            if not Box.query.get(data["id_box"]):
                raise ValueError("id_box invalido")
        elif actor_role_name == ADMIN_ROLE_NAME:
            if target_role_name == ROOT_ROLE_NAME:
                raise PermissionError("No puedes crear un usuario root")
            data["id_box"] = actor.id_box
        else:
            raise PermissionError("No tienes permisos para crear usuarios")

        data["password"] = generate_password_hash(data["password"])

        user = User(**data)
        db.session.add(user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo crear el usuario: valida email/username únicos y referencias de role/box")

        return user

    @staticmethod
    def get_user(id_user, actor=None):
        user = User.query.get(id_user)
        if not user:
            return None

        actor_role_name = UsersService._role_name(actor)
        if actor_role_name != ROOT_ROLE_NAME and user.id_box != actor.id_box:
            return None

        return user

    @staticmethod
    def update_user(id_user, data, actor=None):
        user = User.query.get(id_user)
        if not user:
            return None

        actor_role_name = UsersService._role_name(actor)
        target_role_name = UsersService._role_name(user)
        data = dict(data or {})

        if actor_role_name == ROOT_ROLE_NAME:
            new_role_name = target_role_name
            if data.get("id_role"):
                _, new_role_name = UsersService._resolve_role_name(data["id_role"])
                if new_role_name not in (ROOT_ROLE_NAME, ADMIN_ROLE_NAME):
                    raise PermissionError("Root solo puede asignar el rol admin")

            if new_role_name == ROOT_ROLE_NAME:
                data["id_box"] = None
            elif not data.get("id_box", user.id_box):
                raise ValueError("id_box es requerido para este rol")
        elif actor_role_name == ADMIN_ROLE_NAME:
            if user.id_box != actor.id_box:
                return None

            if target_role_name == ROOT_ROLE_NAME:
                raise PermissionError("No puedes modificar una cuenta root")

            if data.get("id_role"):
                _, new_role_name = UsersService._resolve_role_name(data["id_role"])
                if new_role_name == ROOT_ROLE_NAME:
                    raise PermissionError("No puedes asignar el rol root")

            if user.id_user == actor.id_user and data.get("is_active") is False:
                raise ValueError("No puedes suspender tu propia cuenta")

            data["id_box"] = actor.id_box
        else:
            raise PermissionError("No tienes permisos para modificar usuarios")

        if data.get("password"):
            data["password"] = generate_password_hash(data["password"])

        for key, value in data.items():
            setattr(user, key, value)

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el usuario: valida email/username únicos y referencias de role/box")

        return user

    @staticmethod
    def delete_user(id_user, actor=None):
        actor_role_name = UsersService._role_name(actor)

        # El admin de box solo puede editar/suspender usuarios de su box; nunca eliminarlos.
        if actor_role_name == ADMIN_ROLE_NAME:
            raise PermissionError("No puedes eliminar usuarios; usa suspender en su lugar")

        user = User.query.get(id_user)
        if not user:
            return None

        target_role_name = UsersService._role_name(user)

        if actor_role_name != ROOT_ROLE_NAME:
            raise PermissionError("No tienes permisos para eliminar usuarios")

        if target_role_name == ADMIN_ROLE_NAME:
            raise PermissionError("No se puede eliminar una cuenta admin; usa suspender en su lugar")

        # Trazabilidad: si el usuario ya tiene historial de auditoria, no se elimina
        # fisicamente (rompería el FK de audit_log_json.changed_by); se debe suspender.
        has_audit_history = AuditLogJson.query.filter_by(changed_by=id_user).first() is not None
        if has_audit_history:
            raise ValueError(
                "No se puede eliminar: el usuario tiene historial de auditoría. Usa suspender en su lugar."
            )

        db.session.delete(user)
        db.session.commit()
        return True

    @staticmethod
    def list_users(actor=None):
        if UsersService._role_name(actor) == ROOT_ROLE_NAME:
            return User.query.all()

        return User.query.filter_by(id_box=actor.id_box).all()
