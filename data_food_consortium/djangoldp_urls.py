from django.urls import path
from django.views.generic.base import RedirectView

from .models import Organization, Person, SuppliedProduct
from .models_geojson import MultiPoint, Point
from .views import (
    CacheWebhookView,
    OrganizationImportView,
    OrganizationViewset,
    PersonViewset,
    ProxyWebIDView,
    SuppliedProductViewset,
)
from .views_geojson import PointViewset

urlpatterns = [
    path("profile", ProxyWebIDView.as_view()),
    path("dfc/import/", OrganizationImportView.as_view(), name="csv_import"),
    path(
        "dfc/enterprise-import/",
        RedirectView.as_view(pattern_name="csv_import"),
        name="enterprise_import",
    ),
    path(
        "djangoldp-dfc/webhook/",
        CacheWebhookView.as_view(),
        name="djangoldp-dfc-webhook",
    ),
    path(
        "organizations/",
        OrganizationViewset.urls(
            model=Organization, nested_fields=Organization._meta.nested_fields
        ),
        name="organizations_view",
    ),
    path("enterprises/", RedirectView.as_view(pattern_name="organization-list")),
    path("persons/", PersonViewset.urls(model=Person)),
    path(
        "supplied_products/",
        SuppliedProductViewset.urls(model=SuppliedProduct),
    ),
    path(
        "multipoints/",
        PointViewset.urls(model=MultiPoint),
        name="geojson_multipoints_view",
    ),
    path("points/", PointViewset.urls(model=Point), name="geojson_points_view"),
]
