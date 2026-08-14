from flask import g

from backend.services.roles_service import RolesService


class RolesController:

    @staticmethod
    def create_role(data):
        try:
            role = RolesService.create_role(data, actor=g.current_user)
        except PermissionError as error:
            return {"error": str(error)}, 403
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Rol creado", "role": role.to_dict()}, 201

    @staticmethod
    def get_role(id_role):
        role = RolesService.get_role(id_role)
        if not role:
            return {"error": "Rol no encontrado"}, 404

        return role.to_dict(), 200

    @staticmethod
    def update_role(id_role, data):
        try:
            role = RolesService.update_role(id_role, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not role:
            return {"error": "Rol no encontrado"}, 404

        return {"message": "Rol actualizado", "role": role.to_dict()}, 200

    @staticmethod
    def delete_role(id_role):
        deleted = RolesService.delete_role(id_role)
        if not deleted:
            return {"error": "Rol no encontrado"}, 404

        return {"message": "Rol eliminado"}, 200

    @staticmethod
    def list_roles():
        roles = RolesService.list_roles(actor=g.current_user)
        return [role.to_dict() for role in roles], 200
