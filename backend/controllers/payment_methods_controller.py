from backend.services.payment_methods_service import PaymentMethodsService


class PaymentMethodsController:

    @staticmethod
    def create_payment_method(data):
        try:
            method = PaymentMethodsService.create_payment_method(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Metodo de pago creado", "payment_method": method.to_dict()}, 201

    @staticmethod
    def get_payment_method(id_payment_method):
        method = PaymentMethodsService.get_payment_method(id_payment_method)
        if not method:
            return {"error": "Metodo de pago no encontrado"}, 404

        return method.to_dict(), 200

    @staticmethod
    def update_payment_method(id_payment_method, data):
        try:
            method = PaymentMethodsService.update_payment_method(id_payment_method, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not method:
            return {"error": "Metodo de pago no encontrado"}, 404

        return {"message": "Metodo de pago actualizado", "payment_method": method.to_dict()}, 200

    @staticmethod
    def delete_payment_method(id_payment_method):
        deleted = PaymentMethodsService.delete_payment_method(id_payment_method)
        if not deleted:
            return {"error": "Metodo de pago no encontrado"}, 404

        return {"message": "Metodo de pago eliminado"}, 200

    @staticmethod
    def list_payment_methods():
        methods = PaymentMethodsService.list_payment_methods()
        return [item.to_dict() for item in methods], 200
