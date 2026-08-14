from flask import g

from backend.services.athlete_app_service import AthleteAppService


class AthleteAppController:

    @staticmethod
    def athlete_home(date_value=None):
        try:
            payload = AthleteAppService.athlete_home(g.current_user.id_user, target_date=date_value)
        except ValueError as error:
            return {"error": str(error)}, 400
        return payload, 200

    @staticmethod
    def class_booking_availability(date_value=None):
        try:
            payload = AthleteAppService.class_booking_availability(g.current_user.id_user, target_date=date_value)
        except ValueError as error:
            return {"error": str(error)}, 400
        return payload, 200

    @staticmethod
    def reserve_class(data):
        try:
            row = AthleteAppService.reserve_class(g.current_user.id_user, data)
        except ValueError as error:
            return {"error": str(error)}, 400
        return {"message": "Clase reservada", "reservation": row.to_dict()}, 201

    @staticmethod
    def cancel_reservation(id_reservation):
        try:
            row = AthleteAppService.cancel_reservation(g.current_user.id_user, id_reservation)
        except ValueError as error:
            return {"error": str(error)}, 400

        if row is None:
            return {"error": "Reservacion no encontrada"}, 404

        return {"message": "Reservacion cancelada", "reservation": row.to_dict()}, 200

    @staticmethod
    def booking_history():
        try:
            payload = AthleteAppService.booking_history(g.current_user.id_user)
        except ValueError as error:
            return {"error": str(error)}, 400
        return payload, 200

    @staticmethod
    def my_membership():
        try:
            payload = AthleteAppService.my_membership(g.current_user.id_user)
        except ValueError as error:
            return {"error": str(error)}, 400
        return payload, 200

    @staticmethod
    def register_payment(data):
        try:
            row = AthleteAppService.register_payment(g.current_user.id_user, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Pago registrado", "payment": row.to_dict()}, 201

    @staticmethod
    def list_my_payments():
        try:
            payload = AthleteAppService.list_my_payments(g.current_user.id_user)
        except ValueError as error:
            return {"error": str(error)}, 400
        return payload, 200

    @staticmethod
    def my_performance():
        try:
            payload = AthleteAppService.my_performance(g.current_user.id_user)
        except ValueError as error:
            return {"error": str(error)}, 400
        return payload, 200

    @staticmethod
    def my_health():
        try:
            payload = AthleteAppService.my_health(g.current_user.id_user)
        except ValueError as error:
            return {"error": str(error)}, 400
        return payload, 200

    @staticmethod
    def my_notifications(limit=50):
        try:
            payload = AthleteAppService.my_notifications(g.current_user.id_user, limit=limit)
        except ValueError as error:
            return {"error": str(error)}, 400
        return payload, 200

    @staticmethod
    def my_profile():
        try:
            payload = AthleteAppService.my_profile(g.current_user.id_user)
        except ValueError as error:
            return {"error": str(error)}, 400
        return payload, 200

    @staticmethod
    def update_my_profile(data):
        try:
            payload = AthleteAppService.update_my_profile(g.current_user.id_user, data)
        except ValueError as error:
            return {"error": str(error)}, 400
        return {"message": "Perfil actualizado", "profile": payload}, 200
