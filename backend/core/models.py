from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils import timezone


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ("motorista", "Motorista"),
        ("coordenador", "Coordenador"),
        ("admin", "Administrador"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="motorista")

    def __str__(self):
        return f"{self.user.username} ({self.role})"


class Car(models.Model):
    plate = models.CharField(max_length=10, unique=True, verbose_name="Placa")
    model = models.CharField(max_length=100, verbose_name="Modelo")
    color = models.CharField(max_length=100, verbose_name="Color")
    year = models.PositiveIntegerField(verbose_name="Ano")
    available = models.BooleanField(default=True, verbose_name="Disponível")

    photo_main = models.ImageField(
        upload_to="cars/photos/", null=True, blank=True, verbose_name="Foto Principal"
    )
    photo_front = models.ImageField(
        upload_to="cars/photos/", null=True, blank=True, verbose_name="Foto Frontal"
    )
    photo_back = models.ImageField(
        upload_to="cars/photos/", null=True, blank=True, verbose_name="Foto Traseira"
    )
    photo_left = models.ImageField(
        upload_to="cars/photos/",
        null=True,
        blank=True,
        verbose_name="Foto Lateral Esquerda",
    )
    photo_right = models.ImageField(
        upload_to="cars/photos/",
        null=True,
        blank=True,
        verbose_name="Foto Lateral Direita",
    )
    photo_interior = models.ImageField(
        upload_to="cars/photos/", null=True, blank=True, verbose_name="Foto Interior"
    )

    class Meta:
        verbose_name = "Veículo"
        verbose_name_plural = "Veículos"
        ordering = ["plate"]

    def __str__(self):
        return f"{self.plate} - {self.model}"

    def is_available_for_period(
        self, start_time, end_time, exclude_reservation_id=None
    ):
        """Verifica se o veículo está disponível no período"""
        reservations = self.reservation_set.filter(
            approved=True, start_time__lt=end_time, end_time__gt=start_time
        )
        if exclude_reservation_id:
            reservations = reservations.exclude(id=exclude_reservation_id)
        return not reservations.exists()


class Reservation(models.Model):
    vehicle = models.ForeignKey(Car, on_delete=models.CASCADE, verbose_name="Veículo")
    driver = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Motorista")
    start_time = models.DateTimeField(verbose_name="Data/Hora Início")
    end_time = models.DateTimeField(verbose_name="Data/Hora Término")
    destination = models.CharField(max_length=255, verbose_name="Destino")
    purpose = models.TextField(blank=True, verbose_name="Finalidade")
    approved = models.BooleanField(default=False, verbose_name="Aprovada")
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_reservations",
        verbose_name="Aprovada por",
    )
    approved_at = models.DateTimeField(
        null=True, blank=True, verbose_name="Data de Aprovação"
    )
     
    rejection_reason = models.TextField(
        blank=True, 
        null=True, 
        verbose_name="Motivo da Rejeição"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criada em")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Atualizada em")

    google_calendar_event_id = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="ID Evento Google Calendar"
    )

    STATUS_CHOICES = [
        ("pending", "Pendente"),
        ("approved", "Aprovada"),
        ("in_progress", "Em Andamento"),
        ("completed", "Concluída"),
        ("cancelled", "Cancelada"),
    ]
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="pending", verbose_name="Status"
    )

    class Meta:
        verbose_name = "Reserva"
        verbose_name_plural = "Reservas"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.vehicle.plate} - {self.driver.get_full_name()} ({self.start_time.strftime('%d/%m/%Y')})"

    def clean(self):
        """Validações do modelo"""
        if self.end_time <= self.start_time:
            raise ValidationError(
                "A data de término deve ser posterior à data de início."
            )

        if self.start_time < timezone.now():
            raise ValidationError("Não é possível criar reservas para datas passadas.")

        if not self.vehicle.is_available_for_period(
            self.start_time, self.end_time, exclude_reservation_id=self.pk
        ):
            raise ValidationError("Veículo já reservado para este período.")

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        old_approved = False

        if not is_new:
            old_instance = Reservation.objects.get(pk=self.pk)
            old_approved = old_instance.approved

            if not old_approved and self.approved:
                self.approved_at = timezone.now()
                if hasattr(self, "_approved_by_user"):
                    self.approved_by = self._approved_by_user
                self.status = "approved"

        super().save(*args, **kwargs)

        if self.approved and not old_approved:
            self.sync_to_google_calendar()
        elif self.approved and self.google_calendar_event_id:
            self.update_google_calendar_event()

    def sync_to_google_calendar(self):
        """Sincroniza a reserva com o Google Calendar"""
        from .services.google_calendar import GoogleCalendarService

        try:
            calendar_service = GoogleCalendarService.get_instance()
            event_id = calendar_service.create_event(self)

            if event_id:
                Reservation.objects.filter(pk=self.pk).update(
                    google_calendar_event_id=event_id
                )
        except Exception as e:
            print(f"Erro ao sincronizar com Google Calendar: {e}")

    def update_google_calendar_event(self):
        """Atualiza o evento no Google Calendar"""
        from .services.google_calendar import GoogleCalendarService

        if not self.google_calendar_event_id:
            return

        try:
            calendar_service = GoogleCalendarService.get_instance()
            calendar_service.update_event(self.google_calendar_event_id, self)
        except Exception as e:
            print(f"Erro ao atualizar evento no Google Calendar: {e}")

    def delete(self, *args, **kwargs):
        """Remove o evento do Google Calendar ao deletar a reserva"""
        if self.google_calendar_event_id:
            try:
                from .services.google_calendar import GoogleCalendarService

                calendar_service = GoogleCalendarService.get_instance()
                calendar_service.delete_event(self.google_calendar_event_id)
            except Exception as e:
                print(f"Erro ao remover evento do Google Calendar: {e}")

        super().delete(*args, **kwargs)

    @property
    def duration_hours(self):
        """Retorna a duração em horas"""
        delta = self.end_time - self.start_time
        return delta.total_seconds() / 3600


class Maintenance(models.Model):
    vehicle = models.ForeignKey(Car, on_delete=models.CASCADE, verbose_name="Veículo")
    type = models.CharField(
        max_length=50,
        choices=[
            ("oil_change", "Troca de Óleo"),
            ("cleaning", "Limpeza"),
            ("tire_change", "Troca de Pneus"),
            ("preventive", "Revisão Preventiva"),
            ("corrective", "Manutenção Corretiva"),
            ("inspection", "Vistoria"),
        ],
        verbose_name="Tipo",
    )
    description = models.TextField(blank=True, verbose_name="Descrição")
    cost = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True, verbose_name="Custo"
    )
    performed_at = models.DateField(verbose_name="Data da Manutenção")
    performed_by = models.CharField(
        max_length=255, blank=True, verbose_name="Realizada por"
    )
    next_maintenance_date = models.DateField(
        null=True, blank=True, verbose_name="Próxima Manutenção"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criada em")

    class Meta:
        verbose_name = "Manutenção"
        verbose_name_plural = "Manutenções"
        ordering = ["-performed_at"]

    def __str__(self):
        return f"{self.vehicle.plate} - {self.get_type_display()} ({self.performed_at.strftime('%d/%m/%Y')})"


class Incident(models.Model):
    vehicle = models.ForeignKey(Car, on_delete=models.CASCADE, verbose_name="Veículo")
    reservation = models.ForeignKey(
        Reservation,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Reserva Relacionada",
    )
    description = models.TextField(verbose_name="Descrição")
    severity = models.CharField(
        max_length=20,
        choices=[
            ("low", "Baixa"),
            ("medium", "Média"),
            ("high", "Alta"),
            ("critical", "Crítica"),
        ],
        default="medium",
        verbose_name="Gravidade",
    )
    occurred_at = models.DateTimeField(verbose_name="Data/Hora da Ocorrência")
    location = models.CharField(max_length=255, blank=True, verbose_name="Local")
    reported_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, verbose_name="Reportado por"
    )
    photos = models.JSONField(default=list, blank=True, verbose_name="Fotos")
    resolved = models.BooleanField(default=False, verbose_name="Resolvida")
    resolution_notes = models.TextField(blank=True, verbose_name="Notas de Resolução")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criada em")

    class Meta:
        verbose_name = "Ocorrência"
        verbose_name_plural = "Ocorrências"
        ordering = ["-occurred_at"]

    def __str__(self):
        return f"{self.vehicle.plate} - {self.occurred_at.strftime('%d/%m/%Y %H:%M')}"
