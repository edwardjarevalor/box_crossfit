from flask import g

from backend.services.coach_training_library_service import CoachTrainingLibraryService


class CoachTrainingLibraryController:

    @staticmethod
    def library():
        try:
            payload = CoachTrainingLibraryService.library(g.current_user.id_user)
        except ValueError as error:
            return {"error": str(error)}, 400

        return payload, 200
