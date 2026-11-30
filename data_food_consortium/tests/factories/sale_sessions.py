import factory

from data_food_consortium.models import PhysicalPlace, TemplateSaleSession
from data_food_consortium.tests.factories.models_common import AbstractDFCFactory


class PhysicalPlaceFactory(AbstractDFCFactory):
    name = factory.Faker("word")
    # TODO: address = factory.SubFactory("data_food_consortium.tests.factories.PhysicalPlaceFactory")
    # TODO: main_contact = factory.SubFactory("data_food_consortium.tests.factories.PersonFactory")
    phone_number = factory.Sequence(lambda n: "+44%011d" % n)
    URL = factory.Sequence(lambda n: "https://example.com/%d" % n)
    # TODO: has_geojson_feature = factory.SubFactory("data_food_consortium.tests.factories.GeoFeatureFactory")

    class Meta:
        model = PhysicalPlace


class TemplateSaleSessionFactory(AbstractDFCFactory):
    organization = factory.SubFactory(
        "data_food_consortium.tests.factories.OrganizationFactory"
    )
    hosted_at = factory.SubFactory(
        "data_food_consortium.tests.factories.PhysicalPlaceFactory"
    )
    # TODO: occurs_at = factory.SubFactory("data_food_consortium.tests.factories.VeventFactory")

    class Meta:
        model = TemplateSaleSession
