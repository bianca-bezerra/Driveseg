from django.contrib import admin
from .models import Car, Reservation, Maintenance, Incident


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ("plate", "model", "year", "available")


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ("vehicle", "driver", "start_time", "end_time", "approved")


@admin.register(Maintenance)
class MaintenanceAdmin(admin.ModelAdmin):
    list_display = ("vehicle", "type", "performed_at")


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = ("vehicle", "occurred_at", "reported_by")
