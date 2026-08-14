from backend.services.complementaries_service import ComplementariesService


class ComplementariesController:

    @staticmethod
    def create_complementary(data):
        try:
            item = ComplementariesService.create_complementary(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Complementary creado", "complementary": item.to_dict()}, 201

    @staticmethod
    def get_complementary(id_complementary):
        item = ComplementariesService.get_complementary(id_complementary)
        if not item:
            return {"error": "Complementary no encontrado"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_complementary(id_complementary, data):
        try:
            item = ComplementariesService.update_complementary(id_complementary, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Complementary no encontrado"}, 404

        return {"message": "Complementary actualizado", "complementary": item.to_dict()}, 200

    @staticmethod
    def delete_complementary(id_complementary):
        deleted = ComplementariesService.delete_complementary(id_complementary)
        if not deleted:
            return {"error": "Complementary no encontrado"}, 404

        return {"message": "Complementary eliminado"}, 200

    @staticmethod
    def list_complementaries():
        items = ComplementariesService.list_complementaries()
        return [item.to_dict() for item in items], 200
