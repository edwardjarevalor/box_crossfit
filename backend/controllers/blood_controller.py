from backend.services.blood_service import BloodService


class BloodController:

    @staticmethod
    def create_blood(data):
        try:
            blood = BloodService.create_blood(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Tipo de sangre creado", "blood": blood.to_dict()}, 201

    @staticmethod
    def get_blood(id_blood):
        blood = BloodService.get_blood(id_blood)
        if not blood:
            return {"error": "Tipo de sangre no encontrado"}, 404

        return blood.to_dict(), 200

    @staticmethod
    def update_blood(id_blood, data):
        try:
            blood = BloodService.update_blood(id_blood, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not blood:
            return {"error": "Tipo de sangre no encontrado"}, 404

        return {"message": "Tipo de sangre actualizado", "blood": blood.to_dict()}, 200

    @staticmethod
    def delete_blood(id_blood):
        try:
            deleted = BloodService.delete_blood(id_blood)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not deleted:
            return {"error": "Tipo de sangre no encontrado"}, 404

        return {"message": "Tipo de sangre eliminado"}, 200

    @staticmethod
    def list_blood():
        blood_list = BloodService.list_blood()
        return [blood.to_dict() for blood in blood_list], 200
