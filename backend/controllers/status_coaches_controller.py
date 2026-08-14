from backend.services.status_coaches_service import StatusCoachesService


class StatusCoachesController:

    @staticmethod
    def create_status(data):
        try:
            status = StatusCoachesService.create_status(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Estatus de coach creado", "status_coach": status.to_dict()}, 201

    @staticmethod
    def get_status(id_status_coach):
        status = StatusCoachesService.get_status(id_status_coach)
        if not status:
            return {"error": "Estatus de coach no encontrado"}, 404

        return status.to_dict(), 200

    @staticmethod
    def update_status(id_status_coach, data):
        try:
            status = StatusCoachesService.update_status(id_status_coach, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not status:
            return {"error": "Estatus de coach no encontrado"}, 404

        return {"message": "Estatus de coach actualizado", "status_coach": status.to_dict()}, 200

    @staticmethod
    def delete_status(id_status_coach):
        deleted = StatusCoachesService.delete_status(id_status_coach)
        if not deleted:
            return {"error": "Estatus de coach no encontrado"}, 404

        return {"message": "Estatus de coach eliminado"}, 200

    @staticmethod
    def list_statuses():
        statuses = StatusCoachesService.list_statuses()
        return [status.to_dict() for status in statuses], 200
