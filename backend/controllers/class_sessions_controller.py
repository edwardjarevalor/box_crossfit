from backend.services.class_sessions_service import ClassSessionsService


class ClassSessionsController:

    @staticmethod
    def create_class_session(data):
        try:
            item = ClassSessionsService.create_class_session(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Sesión de clase creada", "class_session": item.to_dict()}, 201

    @staticmethod
    def get_class_session(id_class_session):
        item = ClassSessionsService.get_class_session(id_class_session)
        if not item:
            return {"error": "Sesión de clase no encontrada"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_class_session(id_class_session, data):
        try:
            item = ClassSessionsService.update_class_session(id_class_session, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Sesión de clase no encontrada"}, 404

        return {"message": "Sesión de clase actualizada", "class_session": item.to_dict()}, 200

    @staticmethod
    def delete_class_session(id_class_session):
        deleted = ClassSessionsService.delete_class_session(id_class_session)
        if not deleted:
            return {"error": "Sesión de clase no encontrada"}, 404

        return {"message": "Sesión de clase eliminada"}, 200

    @staticmethod
    def list_class_sessions(id_schedule=None, date_from=None, date_to=None):
        items = ClassSessionsService.list_class_sessions(
            id_schedule=id_schedule, date_from=date_from, date_to=date_to
        )
        return [item.to_dict() for item in items], 200
