from django.contrib import admin
from django.core.exceptions import FieldDoesNotExist
from django_tagulous.admin import TaggedBaseModelAdminMixin
from djangoldp.admin import CSVExportAdminMixin
from guardian.admin import GuardedModelAdmin

from data_food_consortium import (
    models,
    models_common,
    models_geojson,
    models_permissioning,
)
from data_food_consortium.enums import ResourceImportSource, WebhookEventSource
from data_food_consortium.proxy.resource import ProxyRefreshParser
from data_food_consortium.proxy.webhook import WebhookProcessor


class DjangoLDPAdmin(TaggedBaseModelAdminMixin, CSVExportAdminMixin, GuardedModelAdmin):
    """
    Override base class for admin classes, DjangoLDP wide.
    Does not subclass DFCAdmin directly because of MRO problems arising from Tagulous'
     methods injecting its mixin to custom admin classes.
    """


class DFCAdmin(DjangoLDPAdmin):
    pass


@admin.register(models_common.DataServer)
class DataServerAdmin(DFCAdmin):
    pass


@admin.register(models_common.Platform)
class PlatformAdmin(DFCAdmin):
    pass


class DFCModelAdmin(DFCAdmin):
    list_display = ["urlid", "proxy_of", "updated_at"]
    list_filter = ["data_server_source"]
    search_fields = ["urlid", "proxy_of"]
    readonly_fields = ["created_at", "updated_at"]
    export_fields = ["_all_fields"]  # Extension on DjangoLDP export CSV feature.

    def __init__(self, *args):
        super().__init__(*args)
        if self.export_fields == ["_all_fields"]:
            self.export_fields = [
                f.name
                for f in self.model._meta.get_fields()
                if not (f.many_to_many or f.one_to_many)
            ]

    def resolve_verbose_name(self, field_path):
        """Used in DjangoLDP CSV export. Overridden to prioritise RDF format"""
        field = self
        for field_name in field_path.split("__"):
            try:
                field = field.model._meta.get_field(field_name)
            except FieldDoesNotExist:
                return None
        return getattr(field, "rdf_type", field.verbose_name)


@admin.register(models.Organization)
class OrganizationAdmin(DFCModelAdmin):
    search_fields = ["urlid", "proxy_of", "name", "phone_number"]


@admin.register(models.OrganizationAddress)
class OrganizationAddressAdmin(DFCModelAdmin):
    search_fields = [
        "urlid",
        "proxy_of",
        "city",
        "country",
        "postcode",
        "region",
        "street",
        "address_of__urlid",
        "address_of__name",
        "address_of__proxy_of",
    ]


@admin.register(models.SocialMedia)
class SocialMediaAdmin(DFCModelAdmin):
    search_fields = [
        "urlid",
        "proxy_of",
        "url",
        "organization__urlid",
        "organization__name",
        "organization__proxy_of",
    ]


@admin.register(models.Person)
class PersonAdmin(DFCModelAdmin):
    search_fields = [
        "first_name",
        "last_name",
        "proxy_of",
        "urlid",
        "email",
        "phone_number",
    ]


@admin.register(models.Service)
class ServiceAdmin(DFCModelAdmin):
    search_fields = ["urlid", "proxy_of", "name"]
    list_display = ["name"]


@admin.register(models.OrganizationService)
class OrganizationServiceAdmin(DFCModelAdmin):
    search_fields = [
        "urlid",
        "proxy_of",
        "service__name",
        "service__urlid",
        "organization__name",
        "organization__urlid",
        "organization__proxy_of",
    ]
    list_display = ["organization", "service"]
    raw_id_fields = ["organization"]


@admin.register(models.SuppliedProduct)
class SuppliedProductAdmin(DFCModelAdmin):
    search_fields = [
        "urlid",
        "proxy_of",
        "name",
        "has_type",
        "supplied_by__name",
        "supplied_by__urlid",
        "supplied_by__proxy_of",
    ]
    list_display = [
        "urlid",
        "proxy_of",
        "name",
        "has_type",
        "supplied_by",
    ]
    list_filter = ["data_server_source"]


@admin.register(models.CatalogItem)
class CatalogItemAdmin(DFCModelAdmin):
    search_fields = [
        "urlid",
        "proxy_of",
        "managed_by__name",
        "managed_by__urlid",
        "managed_by__proxy_of",
        "references__name",
        "references__urlid",
        "references__proxy_of",
    ]
    list_display = [
        "urlid",
        "proxy_of",
        "managed_by",
        "references",
    ]
    list_filter = ["data_server_source"]
    raw_id_display = ["managed_by", "references"]


@admin.register(models.PhysicalPlace)
class PhysicalPlaceAdmin(DFCModelAdmin):
    search_fields = [
        "urlid",
        "proxy_of",
        "address__city",
        "address__country",
        "address__postcode",
        "address__region",
        "address__street",
        "main_contact__urlid",
        "main_contact__proxy_of",
        "main_contact__first_name",
        "main_contact__last_name",
        "main_contact__email",
        "URL",
        "phone_number",
    ]
    raw_id_fields = ["main_contact"]


@admin.register(models.Coordination)
class CoordinationAdmin(DFCModelAdmin):
    search_fields = [
        "urlid",
        "proxy_of",
        "name",
        "organization__name",
        "organization__urlid",
        "organization__proxy_of",
    ]
    list_display = ["urlid", "name", "organization"]
    raw_id_fields = ["organization"]


@admin.register(models.SaleSession)
class SaleSessionAdmin(DFCModelAdmin):
    list_display = ["urlid", "coordination", "start_date", "end_date"]
    raw_id_fields = ["hosted_at", "coordination"]


@admin.register(models.ShippingOption)
class ShippingOptionAdmin(DFCAdmin):
    list_display = ["urlid", "sale_session", "has_type"]
    list_filter = ["has_type"]
    raw_id_fields = ["sale_session", "picked_up_at", "delivers_at"]


@admin.register(models_geojson.GeoFeatureCollection)
class GeoFeatureCollectionAdmin(DFCAdmin):
    pass


@admin.register(models_geojson.GeoFeature)
class GeoFeatureAdmin(DFCAdmin):
    pass


@admin.register(models_geojson.Point)
class PointAdmin(DFCAdmin):
    pass


@admin.register(models_geojson.LineString)
class LineStringAdmin(DFCAdmin):
    pass


@admin.register(models_geojson.MultiPoint)
class MultiPointAdmin(DFCAdmin):
    pass


@admin.register(models_geojson.MultiLineString)
class MultiLineStringAdmin(DFCAdmin):
    pass


@admin.register(models_geojson.Polygon)
class PolygonAdmin(DFCAdmin):
    pass


@admin.register(models_geojson.MultiPolygon)
class MultiPolygonAdmin(DFCAdmin):
    pass


@admin.register(models_permissioning.AssignedScope)
class AssignedScopeAdmin(DFCAdmin):
    list_display = ["data_server", "scope", "platform", "user", "proxied_obj_urlid"]
    list_filter = ["scope"]
    raw_id_fields = ["user"]
    search_fields = [
        "user__urlid",
        "platform__urlid",
        "data_server__urlid",
        "proxied_obj_urlid",
    ]


@admin.register(models_permissioning.UserTagGrant)
class UserTagGrantAdmin(DFCAdmin):
    list_display = ["user", "data_server"]
    raw_id_fields = ["user"]
    search_fields = [
        "tags__name",
        "data_server__urlid",
        "user__urlid",
        "user__username",
        "user__email",
        "user__first_name",
        "user__last_name",
    ]


@admin.action(description="Retry import")
def retry_import(modeladmin, request, queryset):
    for record in queryset:
        for data_batch in record.data_batches:
            ProxyRefreshParser(
                record.data_server.urlid, ResourceImportSource.ADMIN_SITE
            ).parse(data_batch)


@admin.register(models.ResourceImportRecord)
class ResourceImportRecordAdmin(admin.ModelAdmin):
    list_display = ["import_started_at", "source", "successful", "error_type"]
    list_filter = ["source", "data_server", "successful", "error_type"]
    actions = [retry_import]


@admin.action(description="Retry webhook")
def retry_webhook(modeladmin, request, queryset):
    for record in queryset:
        WebhookProcessor(record.data_server, record.data).process(
            WebhookEventSource.ADMIN_SITE
        )


@admin.register(models.GrantWebhookRecord)
@admin.register(models.RevokeWebhookRecord)
class WebhookRecordAdmin(admin.ModelAdmin):
    list_display = ["completed_at", "data_server", "source"]
    list_filter = ["source"]
    actions = [retry_webhook]
