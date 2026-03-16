# ./reservation/views.py
from django.shortcuts import render
from elisa.utils.mixins import BatchOpsMixins
from rest_framework import viewsets
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter
from .models import Reservation
from .serializers import ReservationSerializer
from .filters import ReservationFilter
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import action
from rest_framework.response import Response
from elisa.utils.mixins import BatchOpsMixins

class ReservationViewSet(BatchOpsMixins, viewsets.ModelViewSet):
    queryset = Reservation.objects.all()
    serializer_class = ReservationSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = ReservationFilter
    ordering_fields = ['id', 'start_time', 'end_time']
    ordering = ['id']
    batch_ops=['create','destroy','update','partial_update']