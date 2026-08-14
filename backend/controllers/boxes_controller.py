from backend.services.boxes_service import BoxesService


class BoxesController:

    @staticmethod
    def create_box(data):
        try:
            box = BoxesService.create_box(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Box creado", "box": box.to_dict()}, 201

    @staticmethod
    def get_box(id_box):
        box = BoxesService.get_box(id_box)
        if not box:
            return {"error": "Box no encontrado"}, 404

        return box.to_dict(), 200

    @staticmethod
    def update_box(id_box, data):
        try:
            box = BoxesService.update_box(id_box, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not box:
            return {"error": "Box no encontrado"}, 404

        return {"message": "Box actualizado", "box": box.to_dict()}, 200

    @staticmethod
    def delete_box(id_box):
        deleted = BoxesService.delete_box(id_box)
        if not deleted:
            return {"error": "Box no encontrado"}, 404

        return {"message": "Box eliminado"}, 200

    @staticmethod
    def list_boxes():
        boxes = BoxesService.list_boxes()
        return [box.to_dict() for box in boxes], 200
