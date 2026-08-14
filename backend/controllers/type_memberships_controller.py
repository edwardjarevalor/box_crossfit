from backend.services.type_memberships_service import TypeMembershipsService


class TypeMembershipsController:

    @staticmethod
    def create_type(data):
        try:
            membership_type = TypeMembershipsService.create_type(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Tipo de membresia creado", "type_membership": membership_type.to_dict()}, 201

    @staticmethod
    def get_type(id_type):
        membership_type = TypeMembershipsService.get_type(id_type)
        if not membership_type:
            return {"error": "Tipo de membresia no encontrado"}, 404

        return membership_type.to_dict(), 200

    @staticmethod
    def update_type(id_type, data):
        try:
            membership_type = TypeMembershipsService.update_type(id_type, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not membership_type:
            return {"error": "Tipo de membresia no encontrado"}, 404

        return {"message": "Tipo de membresia actualizado", "type_membership": membership_type.to_dict()}, 200

    @staticmethod
    def delete_type(id_type):
        deleted = TypeMembershipsService.delete_type(id_type)
        if not deleted:
            return {"error": "Tipo de membresia no encontrado"}, 404

        return {"message": "Tipo de membresia eliminado"}, 200

    @staticmethod
    def list_types():
        items = TypeMembershipsService.list_types()
        return [item.to_dict() for item in items], 200
