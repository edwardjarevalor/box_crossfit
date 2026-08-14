from backend.services.status_athletes_service import StatusAthletesService


class StatusAthletesController:

    @staticmethod
    def get_status(id_status_athlete):
        status = StatusAthletesService.get_status(id_status_athlete)
        if not status:
            return {"error": "Estatus de atleta no encontrado"}, 404

        return status.to_dict(), 200

    @staticmethod
    def list_statuses():
        statuses = StatusAthletesService.list_statuses()
        return [status.to_dict() for status in statuses], 200
