from backend.services.discounts_service import DiscountsService


class DiscountsController:

    @staticmethod
    def create_discount(data):
        try:
            discount = DiscountsService.create_discount(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Descuento creado", "discount": discount.to_dict()}, 201

    @staticmethod
    def get_discount(id_discount):
        discount = DiscountsService.get_discount(id_discount)
        if not discount:
            return {"error": "Descuento no encontrado"}, 404

        return discount.to_dict(), 200

    @staticmethod
    def update_discount(id_discount, data):
        try:
            discount = DiscountsService.update_discount(id_discount, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not discount:
            return {"error": "Descuento no encontrado"}, 404

        return {"message": "Descuento actualizado", "discount": discount.to_dict()}, 200

    @staticmethod
    def delete_discount(id_discount):
        deleted = DiscountsService.delete_discount(id_discount)
        if not deleted:
            return {"error": "Descuento no encontrado"}, 404

        return {"message": "Descuento eliminado"}, 200

    @staticmethod
    def list_discounts(id_box=None, application_rule=None, active_only=False, on_date=None):
        discounts = DiscountsService.list_discounts(
            id_box=id_box,
            application_rule=application_rule,
            active_only=active_only,
            on_date=on_date,
        )
        return [item.to_dict() for item in discounts], 200
