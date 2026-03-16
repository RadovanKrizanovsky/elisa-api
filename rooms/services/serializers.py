# ./rooms/services/serializers.py
from rest_framework import serializers
from rest_framework.serializers import ModelSerializer

from elisa.utils.LeveledSerializer import LeveledModelSerializer
from rooms.models import Room, Equipment, RoomEquipment, RoomGroup, \
    RoomGroupRoom
from users.services.serializers import UserSerializer
class RoomSerializer(LeveledModelSerializer):
    class Meta:
        model = Room
        fields = ['id', 'name', 'capacity', 'building']
        extra_kwargs = {
            'id': {'read_only': True},  # For write operations
        }

class EquipmentSerializer(LeveledModelSerializer):
    class Meta:
        model = Equipment
        fields = ['id', 'name']
        extra_kwargs = {
            'id': {'read_only': True},  # For write operations
        }

class RoomEquipmentSerializer(LeveledModelSerializer):
    class Meta:
        model = RoomEquipment
        fields = ['room', 'equipment', 'count']

class RoomGroupSerializer(LeveledModelSerializer):
    owner = UserSerializer(read_only=True)
    class Meta:
        model = RoomGroup
        fields = ['id', 'name', 'owner']
        extra_kwargs = {
            'id': {'read_only': True},  # For write operations
        }

class RoomGroupRoomSerializer(LeveledModelSerializer):
    class Meta:
        model = RoomGroupRoom
        fields = ['room', 'room_group']
        extra_kwargs = {
            'id': {'read_only': True},  # For write operations
        }

