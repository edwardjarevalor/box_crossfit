from backend.services.status_reservations_service import StatusReservationsService


class StatusReservationsController:

    @staticmethod
    def create_status(data):
        try:
            status = StatusReservationsService.create_status(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Estatus de reservacion creado", "status_reservation": status.to_dict()}, 201

    @staticmethod
    def get_status(id_status_reservation):
        status = StatusReservationsService.get_status(id_status_reservation)
        if not status:
            return {"error": "Estatus de reservacion no encontrado"}, 404

        return status.to_dict(), 200

    @staticmethod
    def update_status(id_status_reservation, data):
        try:
            status = StatusReservationsService.update_status(id_status_reservation, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not status:
            return {"error": "Estatus de reservacion no encontrado"}, 404

        return {"message": "Estatus de reservacion actualizado", "status_reservation": status.to_dict()}, 200

    @staticmethod
    def delete_status(id_status_reservation):
        deleted = StatusReservationsService.delete_status(id_status_reservation)
        if not deleted:
            return {"error": "Estatus de reservacion no encontrado"}, 404

        return {"message": "Estatus de reservacion eliminado"}, 200

    @staticmethod
    def list_statuses():
        statuses = StatusReservationsService.list_statuses()
        return [item.to_dict() for item in statuses], 200
