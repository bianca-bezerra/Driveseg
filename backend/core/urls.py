from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    AuthViewSet,
    CarViewSet,
    ReservationViewSet,
    MaintenanceViewSet,
    IncidentViewSet,
    DriverViewSet
)

router = DefaultRouter()
router.register(r'cars', CarViewSet, basename='car')
router.register(r'reservations', ReservationViewSet, basename='reservation')
router.register(r'maintenances', MaintenanceViewSet, basename='maintenance')
router.register(r'incidents', IncidentViewSet, basename='incident')
router.register(r'drivers', DriverViewSet, basename='driver')
router.register(r'auth', AuthViewSet, basename='auth') 

urlpatterns = [
    path('', include(router.urls)),
]
