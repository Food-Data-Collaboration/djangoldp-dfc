from rest_framework import serializers

from data_food_consortium.models_geojson import MultiPoint, Point
from data_food_consortium.serializers import LDPSerializerDFC


class PointSerializer(LDPSerializerDFC):
    coordinates = serializers.SerializerMethodField()

    def serialize_additional_fields(self, obj, data):
        data = super().serialize_additional_fields(obj, data)
        if isinstance(obj, (Point, MultiPoint)):
            data["coordinates"] = self.get_coordinates(obj)
        return data

    def get_coordinates(self, obj):
        """
        A method field is used in order to access the coords property,
        which formats the coordinates according to the GeoJSON standard.
        """
        return obj.coords
