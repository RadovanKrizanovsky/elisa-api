# ./rooms/services/filters.py
import django_filters
from rooms.models import Room, Equipment, RoomEquipment, RoomGroup, \
    RoomGroupRoom


class RoomFilter(django_filters.FilterSet):
    class Meta:
        model = Room
        fields = {
            'id': ['exact', 'in'],
            'name': ['exact', 'iregex', 'icontains'],
            'capacity': ['exact', 'gte', 'lte'],
            'building': ['exact', 'in'],
            'building__name': ['exact', 'iregex', 'icontains'],
            'building__abbrev': ['exact', 'iregex', 'icontains'],
            'equipment': ['exact', 'in'],
            'equipment__name': ['exact', 'iregex', 'icontains'],
        }

class EquipmentFilter(django_filters.FilterSet):
    class Meta:
        model = Equipment
        fields = {
            'id': ['exact', 'in'],
            'name': ['exact', 'iregex', 'icontains'],
        }

class RoomEquipmentFilter(django_filters.FilterSet):
    class Meta:
        model = RoomEquipment
        fields = {
            'room': ['exact', 'in'],
            'room__name': ['exact', 'iregex', 'icontains'],
            'equipment': ['exact', 'in'],
            'equipment__name': ['exact', 'iregex', 'icontains'],
            'count': ['exact', 'gte', 'lte'],
            'room__building': ['exact', 'in'],
            'room__building__abbrev': ['exact', 'iregex', 'icontains'],
            'room__building__name': ['exact', 'iregex', 'icontains'],
        }

class RoomGroupFilter(django_filters.FilterSet):
    class Meta:
        model = RoomGroup
        fields = {
            'id': ['exact', 'in'],
            'name': ['exact', 'iregex', 'icontains'],
            'owner': ['exact', 'in'],
            'owner__username': ['exact', 'iregex', 'icontains'],
        }

class RoomGroupRoomFilter(django_filters.FilterSet):
    class Meta:
        model = RoomGroupRoom
        fields = {
            'room': ['exact', 'in'],
            'room__name': ['exact', 'iregex', 'icontains'],
            'room__building': ['exact', 'in'],
            'room__building__abbrev': ['exact', 'iregex', 'icontains'],
            'room__building__name': ['exact', 'iregex', 'icontains'],
            'room__equipment': ['exact', 'in'],
            'room__equipment__name': ['exact', 'iregex', 'icontains'],
        }
        
