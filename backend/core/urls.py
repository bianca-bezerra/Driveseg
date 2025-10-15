from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import (
    CarViewSet,
    ReservationViewSet,
    MaintenanceViewSet,
    IncidentViewSet,
    RegisterView,
    LoginView,
    LogoutView,
    ChangePasswordView,
    user_profile,
    update_profile,
)

router = DefaultRouter()
router.register(r"cars", CarViewSet, basename="car")
router.register(r"reservations", ReservationViewSet, basename="reservation")
router.register(r"maintenances", MaintenanceViewSet, basename="maintenance")
router.register(r"incidents", IncidentViewSet, basename="incident")

urlpatterns = [
    path("", include(router.urls)),
    path("auth/register/", RegisterView.as_view(), name="register"),
    path("auth/login/", LoginView.as_view(), name="login"),
    path("auth/logout/", LogoutView.as_view(), name="logout"),
    path("auth/change-password/", ChangePasswordView.as_view(), name="change-password"),
    path("auth/profile/", user_profile, name="user-profile"),
    path("auth/profile/update/", update_profile, name="update-profile"),
]
