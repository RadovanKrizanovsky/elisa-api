from rest_framework import serializers
from building.models import Building, UserBuildingRole
from elisa.utils.LeveledSerializer import LeveledModelSerializer


class BuildingSerializer(LeveledModelSerializer):
    class Meta:
        model = Building
        fields = ['id', 'name', 'abbrev']
        extra_kwargs = {
            'id': {'read_only': True},  # For write operations
        }

class UserBuildingRoleSerializer(LeveledModelSerializer):
    class Meta:
        model = UserBuildingRole
        fields = ['user', 'department', 'name']
        extra_kwargs = {
            'id': {'read_only': True},  # For write operations
        }
