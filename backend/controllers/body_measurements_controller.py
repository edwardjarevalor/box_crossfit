from backend.services.body_measurements_service import BodyMeasurementsService


class BodyMeasurementsController:

    @staticmethod
    def create_measurement(data):
        try:
            item = BodyMeasurementsService.create_measurement(data)
        except ValueError as error:
            return {"error": str(error)}, 400

        return {"message": "Medicion corporal creada", "body_measurement": item.to_dict()}, 201

    @staticmethod
    def get_measurement(id_measurement):
        item = BodyMeasurementsService.get_measurement(id_measurement)
        if not item:
            return {"error": "Medicion corporal no encontrada"}, 404

        return item.to_dict(), 200

    @staticmethod
    def update_measurement(id_measurement, data):
        try:
            item = BodyMeasurementsService.update_measurement(id_measurement, data)
        except ValueError as error:
            return {"error": str(error)}, 400

        if not item:
            return {"error": "Medicion corporal no encontrada"}, 404

        return {"message": "Medicion corporal actualizada", "body_measurement": item.to_dict()}, 200

    @staticmethod
    def delete_measurement(id_measurement):
        deleted = BodyMeasurementsService.delete_measurement(id_measurement)
        if not deleted:
            return {"error": "Medicion corporal no encontrada"}, 404

        return {"message": "Medicion corporal eliminada"}, 200

    @staticmethod
    def list_measurements(id_athlete=None, date_from=None, date_to=None):
        try:
            items = BodyMeasurementsService.list_measurements(
                id_athlete=id_athlete,
                date_from=date_from,
                date_to=date_to,
            )
        except ValueError as error:
            return {"error": str(error)}, 400

        return [item.to_dict() for item in items], 200
