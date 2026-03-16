# ./subjects/urls.py
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import groups, SubjectGroupViewSet, \
    SubjectUserCollisionViewSet, SubjectUserRoleViewSet, SubjectViewSet



router = DefaultRouter()
router.register(r'subjects', SubjectViewSet)
router.register(r'subject-user-roles', SubjectUserRoleViewSet)
router.register(r'subject-user-collisions', SubjectUserCollisionViewSet)
router.register(r'subject-groups', SubjectGroupViewSet)
urlpatterns = router.urls

urlpatterns += [
    path('subject-groups-counts/', groups, name='subject-groups-counts'),
]
