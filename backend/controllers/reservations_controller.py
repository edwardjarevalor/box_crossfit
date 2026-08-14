from flask import g

from backend.services.reservations_service import ReservationsService


class ReservationsController:

    @staticmethod
    def create_reservation(data):
        try:
            reservation = ReservationsService.create_reservation(data, actor=g.current_user)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Reservacion creada", "reservation": reservation.to_dict()}, 201

    @staticmethod
    def get_reservation(id_reservation):
        reservation = ReservationsService.get_reservation(id_reservation, actor=g.current_user)
        if not reservation:
            return {"error": "Reservacion no encontrada"}, 404

        return reservation.to_dict(), 200

    @staticmethod
    def update_reservation(id_reservation, data):
        try:
            reservation = ReservationsService.update_reservation(
                id_reservation, data, actor=g.current_user
            )
        except ValueError as error:
            return {"error": str(error)}, 400

        if not reservation:
            return {"error": "Reservacion no encontrada"}, 404

        return {"message": "Reservacion actualizada", "reservation": reservation.to_dict()}, 200

    @staticmethod
    def cancel_reservation(id_reservation):
        try:
            reservation = ReservationsService.cancel_reservation(
                id_reservation, actor=g.current_user
            )
        except ValueError as error:
            return {"error": str(error)}, 400

        if not reservation:
            return {"error": "Reservacion no encontrada"}, 404

        return {"message": "Reservacion cancelada", "reservation": reservation.to_dict()}, 200

    @staticmethod
    def delete_reservation(id_reservation):
        deleted = ReservationsService.delete_reservation(id_reservation, actor=g.current_user)
        if not deleted:
            return {"error": "Reservacion no encontrada"}, 404

        return {"message": "Reservacion eliminada"}, 200

    @staticmethod
    def list_reservations():
        reservations = ReservationsService.list_reservations(actor=g.current_user)
        return [item.to_dict() for item in reservations], 200
