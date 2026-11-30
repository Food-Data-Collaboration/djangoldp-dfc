from django.contrib.auth import get_user_model
from django.test import TestCase
from djangoldp.models import Model
from rest_framework.test import APIClient

from data_food_consortium.models import Organization
from data_food_consortium.models_geojson import GeoFeature, Point
from data_food_consortium.tests.factories import TemplateSaleSessionFactory


class TestGet(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = get_user_model().objects.create_user(
            username="john",
            email="jlennon@beatles.com",
            password="glass onion",
            is_superuser=True,
        )
        self.client.force_authenticate(self.user)

    def test_get_organization_distribution_points(self):
        point = Point.objects.create(coordinates="(0,0)")
        feature = GeoFeature.objects.create(geometry=point)

        template_sale_session = TemplateSaleSessionFactory()
        physical_place = template_sale_session.hosted_at
        physical_place.has_geojson_feature = feature
        physical_place.save()

        response = self.client.get(
            Model.resource(Organization), content_type="application/ld+json"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["ldp:contains"]), 1)
        org = response.data["ldp:contains"][0]
        self.assertEqual(org["distribution_points"], [point.coordinates])
