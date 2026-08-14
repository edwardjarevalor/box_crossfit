from backend.services.cooldowns_service import CooldownsService


class CooldownsController:

    @staticmethod
    def create_cooldown(data):
        try:
            item = CooldownsService.create_cooldown(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Cooldown creado", "cooldown": item.to_dict()}, 201

    @staticmethod
    def get_cooldown(id_cooldown):
        item = CooldownsService.get_cooldown(id_cooldown)
        if not item:
            return {"error": "Cooldown no encontrado"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_cooldown(id_cooldown, data):
        try:
            item = CooldownsService.update_cooldown(id_cooldown, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Cooldown no encontrado"}, 404

        return {"message": "Cooldown actualizado", "cooldown": item.to_dict()}, 200

    @staticmethod
    def delete_cooldown(id_cooldown):
        deleted = CooldownsService.delete_cooldown(id_cooldown)
        if not deleted:
            return {"error": "Cooldown no encontrado"}, 404

        return {"message": "Cooldown eliminado"}, 200

    @staticmethod
    def list_cooldowns():
        items = CooldownsService.list_cooldowns()
        return [item.to_dict() for item in items], 200
