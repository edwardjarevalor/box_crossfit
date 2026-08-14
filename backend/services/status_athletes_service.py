from backend.models.status_athletes import StatusAthlete


class StatusAthletesService:

    @staticmethod
    def get_status(id_status_athlete):
        return StatusAthlete.query.get(id_status_athlete)

    @staticmethod
    def list_statuses():
        return StatusAthlete.query.order_by(StatusAthlete.id_status_athlete.asc()).all()
