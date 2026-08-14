from sqlalchemy.exc import IntegrityError

from backend.app.extensions import db
from backend.models.roles import Role

# Unicos 4 roles validos para usuarios de la plataforma; renombrarlos o eliminarlos
# rompería el aislamiento por box y la jerarquía root/admin/coach/atleta.
PROTECTED_ROLE_NAMES = {"root", "admin", "coach", "atleta"}


class RolesService:

    @staticmethod
    def create_role(data, actor=None):
        # El sistema solo soporta los 4 roles fijos (permisos/vistas estan hardcodeados por nombre);
        # un rol nuevo no tendria ningun modulo ni vista asignada, por lo que no se permite crearlos.
        raise PermissionError(
            "No se pueden crear roles nuevos: el sistema solo admite root, admin, coach y atleta"
        )

    @staticmethod
    def get_role(id_role):
        return Role.query.get(id_role)

    @staticmethod
    def update_role(id_role, data):
        role = Role.query.get(id_role)
        if not role:
            return None

        if not data:
            raise ValueError("Se requiere un JSON con datos para actualizar")

        current_name = role.name.strip().lower()
        if "name" in data and data["name"] is not None:
            new_name = str(data["name"]).strip()
            if current_name in PROTECTED_ROLE_NAMES and new_name.strip().lower() != current_name:
                raise ValueError("No se puede renombrar un rol del sistema (root/admin/coach/athlete)")
            role.name = new_name
        if "description" in data:
            role.description = data["description"]

        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ValueError("No se pudo actualizar el rol: name debe ser unico")

        return role

    @staticmethod
    def delete_role(id_role):
        role = Role.query.get(id_role)
        if not role:
            return None

        if role.name.strip().lower() in PROTECTED_ROLE_NAMES:
            raise ValueError("No se puede eliminar un rol del sistema (root/admin/coach/athlete)")

        db.session.delete(role)
        db.session.commit()
        return True

    @staticmethod
    def list_roles(actor=None):
        roles = Role.query.order_by(Role.id_role.asc()).all()

        actor_role_name = (actor.role.name.strip().lower() if actor and actor.role else "")
        if actor_role_name != "root":
            roles = [role for role in roles if role.name.strip().lower() != "root"]

        return roles
