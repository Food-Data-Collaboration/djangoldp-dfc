from djangoldp.filters import SearchByQueryParamFilterBackend
from djangoldp_open_world_model.views import OpenWorldLDPViewSet

from data_food_consortium.filters import DFCGrantedPermissionsFilterBackend
from data_food_consortium.serializers_geojson import PointSerializer


class PointViewset(OpenWorldLDPViewSet):
    filter_backends = [
        DFCGrantedPermissionsFilterBackend,
        SearchByQueryParamFilterBackend,
    ]
    serializer_class = PointSerializer
