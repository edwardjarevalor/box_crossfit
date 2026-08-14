from backend.services.skills_service import SkillsService


class SkillsController:

    @staticmethod
    def create_skill(data):
        try:
            item = SkillsService.create_skill(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Skill creado", "skill": item.to_dict()}, 201

    @staticmethod
    def get_skill(id_skill):
        item = SkillsService.get_skill(id_skill)
        if not item:
            return {"error": "Skill no encontrado"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_skill(id_skill, data):
        try:
            item = SkillsService.update_skill(id_skill, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Skill no encontrado"}, 404

        return {"message": "Skill actualizado", "skill": item.to_dict()}, 200

    @staticmethod
    def delete_skill(id_skill):
        deleted = SkillsService.delete_skill(id_skill)
        if not deleted:
            return {"error": "Skill no encontrado"}, 404

        return {"message": "Skill eliminado"}, 200

    @staticmethod
    def list_skills():
        items = SkillsService.list_skills()
        return [item.to_dict() for item in items], 200
