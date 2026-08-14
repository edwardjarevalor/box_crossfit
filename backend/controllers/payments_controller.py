from flask import g

from backend.services.payments_service import PaymentsService


class PaymentsController:

    @staticmethod
    def create_payment(data):
        try:
            payment = PaymentsService.create_payment(data, actor=g.current_user)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Pago registrado", "payment": payment.to_dict()}, 201

    @staticmethod
    def get_payment(id_payment):
        payment = PaymentsService.get_payment(id_payment, actor=g.current_user)
        if not payment:
            return {"error": "Pago no encontrado"}, 404

        return payment.to_dict(), 200

    @staticmethod
    def update_payment(id_payment, data):
        try:
            payment = PaymentsService.update_payment(id_payment, data, actor=g.current_user)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not payment:
            return {"error": "Pago no encontrado"}, 404

        return {"message": "Pago actualizado", "payment": payment.to_dict()}, 200

    @staticmethod
    def delete_payment(id_payment):
        deleted = PaymentsService.delete_payment(id_payment, actor=g.current_user)
        if not deleted:
            return {"error": "Pago no encontrado"}, 404

        return {"message": "Pago eliminado"}, 200

    @staticmethod
    def list_payments():
        payments = PaymentsService.list_payments(actor=g.current_user)
        return [item.to_dict() for item in payments], 200
