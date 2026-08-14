from backend.services.movement_patterns_service import MovementPatternsService


class MovementPatternsController:

    @staticmethod
    def create_pattern(data):
        try:
            item = MovementPatternsService.create_pattern(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Patron de movimiento creado", "movement_pattern": item.to_dict()}, 201

    @staticmethod
    def get_pattern(id_pattern):
        item = MovementPatternsService.get_pattern(id_pattern)
        if not item:
            return {"error": "Patron de movimiento no encontrado"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_pattern(id_pattern, data):
        try:
            item = MovementPatternsService.update_pattern(id_pattern, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Patron de movimiento no encontrado"}, 404

        return {"message": "Patron de movimiento actualizado", "movement_pattern": item.to_dict()}, 200

    @staticmethod
    def delete_pattern(id_pattern):
        deleted = MovementPatternsService.delete_pattern(id_pattern)
        if not deleted:
            return {"error": "Patron de movimiento no encontrado"}, 404

        return {"message": "Patron de movimiento eliminado"}, 200

    @staticmethod
    def list_patterns():
        items = MovementPatternsService.list_patterns()
        return [item.to_dict() for item in items], 200
