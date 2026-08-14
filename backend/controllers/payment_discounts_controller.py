from backend.services.payment_discounts_service import PaymentDiscountsService


class PaymentDiscountsController:

    @staticmethod
    def create_payment_discount(data):
        try:
            payment_discount = PaymentDiscountsService.create_payment_discount(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {
            "message": "Descuento aplicado",
            "payment_discount": payment_discount.to_dict(),
        }, 201

    @staticmethod
    def get_payment_discount(id_payment_discount):
        payment_discount = PaymentDiscountsService.get_payment_discount(id_payment_discount)
        if not payment_discount:
            return {"error": "Descuento aplicado no encontrado"}, 404

        return payment_discount.to_dict(), 200

    @staticmethod
    def update_payment_discount(id_payment_discount, data):
        try:
            payment_discount = PaymentDiscountsService.update_payment_discount(id_payment_discount, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not payment_discount:
            return {"error": "Descuento aplicado no encontrado"}, 404

        return {
            "message": "Descuento aplicado actualizado",
            "payment_discount": payment_discount.to_dict(),
        }, 200

    @staticmethod
    def delete_payment_discount(id_payment_discount):
        deleted = PaymentDiscountsService.delete_payment_discount(id_payment_discount)
        if not deleted:
            return {"error": "Descuento aplicado no encontrado"}, 404

        return {"message": "Descuento aplicado eliminado"}, 200

    @staticmethod
    def list_payment_discounts(id_payment=None):
        items = PaymentDiscountsService.list_payment_discounts(id_payment=id_payment)
        return [item.to_dict() for item in items], 200
