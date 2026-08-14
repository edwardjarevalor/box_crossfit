from backend.services.access_service import AccessService


class AccessController:

    @staticmethod
    def login(data):
        try:
            payload = AccessService.login(data)
        except PermissionError as error:
            return {"error": str(error)}, 403
        except ValueError as error:
            return {"error": str(error)}, 401

        return payload, 200

    @staticmethod
    def logout():
        AccessService.logout()
        return {"message": "Sesión cerrada"}, 200

    @staticmethod
    def me():
        return AccessService.me(), 200

    @staticmethod
    def navigation():
        return AccessService.navigation(), 200

    @staticmethod
    def permissions_summary():
        return AccessService.permissions_summary(), 200

    @staticmethod
    def authorize_module(data):
        try:
            module_key = (data or {}).get("module")
            action = ((data or {}).get("action") or "read").lower()
            allowed = AccessService.can_access(module_key, action)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"module": module_key, "action": action, "allowed": allowed}, 200
