from flask import g

from backend.services.classes_service import ClassesService


class ClassesController:

    @staticmethod
    def create_class(data):
        try:
            item = ClassesService.create_class(data, actor=g.current_user)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Clase creada", "class": item.to_dict()}, 201

    @staticmethod
    def get_class(id_class):
        item = ClassesService.get_class(id_class, actor=g.current_user)
        if not item:
            return {"error": "Clase no encontrada"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_class(id_class, data):
        try:
            item = ClassesService.update_class(id_class, data, actor=g.current_user)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Clase no encontrada"}, 404

        return {"message": "Clase actualizada", "class": item.to_dict()}, 200

    @staticmethod
    def delete_class(id_class):
        deleted = ClassesService.delete_class(id_class, actor=g.current_user)
        if not deleted:
            return {"error": "Clase no encontrada"}, 404

        return {"message": "Clase eliminada"}, 200

    @staticmethod
    def list_classes():
        items = ClassesService.list_classes(actor=g.current_user)
        return [item.to_dict() for item in items], 200
