from django.contrib.contenttypes.models import ContentType
from django.db.models import Q
from django.template.defaultfilters import striptags
from djangoldp_open_world_model.serializers import OpenWorldLDPSerializer
from rest_framework import fields, serializers

from data_food_consortium.models import Organization, PhysicalPlace
from data_food_consortium.models_geojson import GeoFeature, MultiPoint, Point


class StrippedHTMLCharField(fields.CharField):
    def to_internal_value(self, data):
        return striptags(super().to_internal_value(data))


class LDPSerializerDFC(OpenWorldLDPSerializer):
    pass


class OrganizationSerializer(LDPSerializerDFC):
    description = StrippedHTMLCharField(
        allow_blank=True, allow_null=True, required=False
    )
    long_description = StrippedHTMLCharField(
        allow_blank=True, allow_null=True, required=False
    )
    distribution_points = serializers.SerializerMethodField()
    total_delivery_area = serializers.SerializerMethodField()

    def serialize_additional_fields(self, obj, data):
        data = super().serialize_additional_fields(obj, data)
        if isinstance(obj, Organization):
            data["distribution_points"] = self.get_distribution_points(obj)
            data["total_delivery_area"] = self.get_total_delivery_area(obj)
        return data

    def _get_physical_place_features_of_content_type(self, obj, content_type):
        # Distinct physical places from all the Organization's TemplateSaleSessions.
        distinct_physical_places = PhysicalPlace.objects.filter(
            id__in=obj.template_sale_sessions.values("hosted_at").distinct()
        )
        # All Features of type Point defining those Physical Places.
        return GeoFeature.objects.filter(
            Q(id__in=distinct_physical_places.values("has_geojson_feature").distinct())
            & Q(content_type=content_type)
        )

    def get_distribution_points(self, obj):
        """
        A list of geojson:Point members from the template sale sessions linked to this organisation (via Feature)
        """
        point_ct = ContentType.objects.get(
            app_label="data_food_consortium", model="point"
        )
        points_ids = (
            self._get_physical_place_features_of_content_type(obj, point_ct)
            .values("object_id")
            .distinct()
        )

        return list(
            Point.objects.filter(id__in=points_ids).values_list(
                "coordinates", flat=True
            )
        )

    def get_total_delivery_area(self, obj):
        """
        A list of serialized Polygons linked to this organisation (via Feature)
        """
        polygon_ct = ContentType.objects.get(
            app_label="data_food_consortium", model="polygon"
        )
        multi_points = MultiPoint.objects.filter(
            polygon_id__in=(
                self._get_physical_place_features_of_content_type(obj, polygon_ct)
                .values("object_id")
                .distinct()
            )
        )
        return [m.coords for m in multi_points]


class ProductSerializer(LDPSerializerDFC):
    description = StrippedHTMLCharField(
        allow_blank=True, allow_null=True, required=False
    )
    has_type = serializers.CharField(
        required=False
    )  # Not required to be a known ProductType.
