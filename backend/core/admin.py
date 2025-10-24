from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import Car, Reservation, Maintenance, Incident, UserProfile


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = "Perfil"


class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)


admin.site.unregister(User)
admin.site.register(User, UserAdmin)


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ["plate", "model", "year", "color", "available"]
    list_filter = ["available", "year"]
    search_fields = ["plate", "model"]


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = [
        "vehicle",
        "driver",
        "start_time",
        "end_time",
        "destination",
        "approved",
        "status",
    ]
    list_filter = ["approved", "status", "vehicle"]
    search_fields = ["destination", "vehicle__plate", "driver__username"]
    date_hierarchy = "start_time"


@admin.register(Maintenance)
class MaintenanceAdmin(admin.ModelAdmin):
    list_display = ["vehicle", "type", "performed_at", "cost", "next_maintenance_date"]
    list_filter = ["type", "vehicle"]
    search_fields = ["vehicle__plate", "description"]
    date_hierarchy = "performed_at"


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = [
        "vehicle",
        "severity",
        "occurred_at",
        "reported_by",
        "resolved",
    ]
    list_filter = ["severity", "resolved", "vehicle"]
    search_fields = ["vehicle__plate", "description", "location"]
    date_hierarchy = "occurred_at"


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "role"]
    list_filter = ["role"]
    search_fields = ["user__username", "user__first_name", "user__last_name"]
