from backend.services.notifications_config_service import NotificationsConfigService


class NotificationsConfigController:

    @staticmethod
    def create_config(data):
        try:
            item = NotificationsConfigService.create_config(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Configuracion de notificaciones creada", "notifications_config": item.to_dict()}, 201

    @staticmethod
    def get_config(id_config):
        item = NotificationsConfigService.get_config(id_config)
        if not item:
            return {"error": "Configuracion no encontrada"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_config(id_config, data):
        try:
            item = NotificationsConfigService.update_config(id_config, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Configuracion no encontrada"}, 404

        return {"message": "Configuracion actualizada", "notifications_config": item.to_dict()}, 200

    @staticmethod
    def delete_config(id_config):
        deleted = NotificationsConfigService.delete_config(id_config)
        if not deleted:
            return {"error": "Configuracion no encontrada"}, 404

        return {"message": "Configuracion eliminada"}, 200

    @staticmethod
    def list_configs(id_box=None):
        items = NotificationsConfigService.list_configs(id_box=id_box)
        return [item.to_dict() for item in items], 200
