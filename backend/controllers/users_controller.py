from flask import g

from backend.services.users_service import UsersService

class UsersController:

    @staticmethod
    def create_user(data):
        try:
            user = UsersService.create_user(data, actor=g.current_user)
        except PermissionError as error:
            return {"error": str(error)}, 403
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Usuario creado", "user": user.to_dict()}, 201

    @staticmethod
    def get_user(id_user):
        user = UsersService.get_user(id_user, actor=g.current_user)
        if not user:
            return {"error": "Usuario no encontrado"}, 404
        return user.to_dict(), 200

    @staticmethod
    def update_user(id_user, data):
        try:
            user = UsersService.update_user(id_user, data, actor=g.current_user)
        except PermissionError as error:
            return {"error": str(error)}, 403
        except ValueError as error:
            return {"error": str(error)}, 400

        if not user:
            return {"error": "Usuario no encontrado"}, 404
        return {"message": "Usuario actualizado", "user": user.to_dict()}, 200

    @staticmethod
    def delete_user(id_user):
        try:
            deleted = UsersService.delete_user(id_user, actor=g.current_user)
        except PermissionError as error:
            return {"error": str(error)}, 403
        except ValueError as error:
            return {"error": str(error)}, 400

        if not deleted:
            return {"error": "Usuario no encontrado"}, 404
        return {"message": "Usuario eliminado"}, 200

    @staticmethod
    def list_users():
        users = UsersService.list_users(actor=g.current_user)
        return [u.to_dict() for u in users], 200
