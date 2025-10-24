from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Car, Reservation, Maintenance, Incident, UserProfile
from django.contrib.auth.password_validation import validate_password
from rest_framework.validators import UniqueValidator


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="get_full_name", read_only=True)
    role = serializers.CharField(source="profile.role", read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "role",
        ]
        read_only_fields = ["id"]


class DriverSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listar motoristas"""

    full_name = serializers.CharField(source="get_full_name", read_only=True)
    role = serializers.CharField(source="profile.role", read_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "full_name", "first_name", "last_name", "role"]
        read_only_fields = ["id", "username", "full_name", "role"]


class CarSerializer(serializers.ModelSerializer):
    is_currently_available = serializers.SerializerMethodField()
    total_reservations = serializers.SerializerMethodField()
    photos = serializers.SerializerMethodField()

    class Meta:
        model = Car
        fields = [
            "id",
            "plate",
            "model",
            "year",
            "color",
            "available",
            "is_currently_available",
            "total_reservations",
            "photo_main",
            "photo_front",
            "photo_back",
            "photo_left",
            "photo_right",
            "photo_interior",
            "photos",
        ]

    def get_is_currently_available(self, obj):
        """Verifica se o carro está disponível agora"""
        from django.utils import timezone

        now = timezone.now()
        return obj.is_available_for_period(now, now)

    def get_total_reservations(self, obj):
        """Total de reservas do veículo"""
        return obj.reservation_set.filter(approved=True).count()

    def get_photos(self, obj):
        """Retorna URLs de todas as fotos disponíveis"""
        request = self.context.get("request")
        photos = {}

        for field in [
            "photo_main",
            "photo_front",
            "photo_back",
            "photo_left",
            "photo_right",
            "photo_interior",
        ]:
            photo = getattr(obj, field)
            if photo:
                if request:
                    photos[field] = request.build_absolute_uri(photo.url)
                else:
                    photos[field] = photo.url
            else:
                photos[field] = None

        return photos


class ReservationListSerializer(serializers.ModelSerializer):
    driver_name = serializers.CharField(source="driver.get_full_name", read_only=True)
    vehicle_info = serializers.CharField(source="vehicle.__str__", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    duration_hours = serializers.FloatField(read_only=True)

    class Meta:
        model = Reservation
        fields = [
            "id",
            "vehicle",
            "vehicle_info",
            "driver",
            "driver_name",
            "start_time",
            "end_time",
            "destination",
            "approved",
            "status",
            "status_display",
            "created_at",
            "duration_hours",
            "google_calendar_event_id",
        ]


class ReservationDetailSerializer(serializers.ModelSerializer):
    driver = UserSerializer(read_only=True)
    vehicle = CarSerializer(read_only=True)
    approved_by = UserSerializer(read_only=True)
    driver_id = serializers.IntegerField(write_only=True, required=False)
    vehicle_id = serializers.IntegerField(write_only=True)
    duration_hours = serializers.FloatField(read_only=True)

    class Meta:
        model = Reservation
        fields = [
            "id",
            "vehicle",
            "vehicle_id",
            "driver",
            "driver_id",
            "start_time",
            "end_time",
            "destination",
            "purpose",
            "approved",
            "approved_by",
            "approved_at",
            "status",
            "created_at",
            "updated_at",
            "duration_hours",
            "google_calendar_event_id",
        ]
        read_only_fields = ["approved_by", "approved_at", "google_calendar_event_id"]

    def validate(self, data):
        """Validações customizadas"""
        start_time = data.get("start_time")
        end_time = data.get("end_time")
        vehicle_id = data.get("vehicle_id")

        if end_time <= start_time:
            raise serializers.ValidationError(
                "A data de término deve ser posterior à data de início."
            )

        try:
            vehicle = Car.objects.get(id=vehicle_id)
            exclude_id = self.instance.id if self.instance else None

            if not vehicle.is_available_for_period(start_time, end_time, exclude_id):
                raise serializers.ValidationError(
                    "Veículo já reservado para este período."
                )
        except Car.DoesNotExist:
            raise serializers.ValidationError("Veículo não encontrado.")

        return data

    def create(self, validated_data):
        """Cria a reserva com lógica de permissões"""
        request = self.context.get("request")
        user = request.user if request else None

        if "driver_id" not in validated_data:
            if user and user.is_authenticated:
                validated_data["driver_id"] = user.id
            else:
                first_user = User.objects.first()
                if first_user:
                    validated_data["driver_id"] = first_user.id
                else:
                    raise serializers.ValidationError(
                        "É necessário ter pelo menos um usuário cadastrado."
                    )
        else:
            if user and user.is_authenticated:
                user_role = (
                    getattr(user.profile, "role", "motorista")
                    if hasattr(user, "profile")
                    else "motorista"
                )

                if validated_data["driver_id"] != user.id:
                    if user_role not in ["admin", "coordenador"] and not user.is_staff:
                        raise serializers.ValidationError(
                            "Você não tem permissão para criar reservas para outros usuários."
                        )

        return super().create(validated_data)


class MaintenanceSerializer(serializers.ModelSerializer):
    vehicle_info = serializers.CharField(source="vehicle.__str__", read_only=True)
    type_display = serializers.CharField(source="get_type_display", read_only=True)

    class Meta:
        model = Maintenance
        fields = [
            "id",
            "vehicle",
            "vehicle_info",
            "type",
            "type_display",
            "description",
            "cost",
            "performed_at",
            "performed_by",
            "next_maintenance_date",
            "created_at",
        ]


class IncidentSerializer(serializers.ModelSerializer):
    vehicle_info = serializers.CharField(source="vehicle.__str__", read_only=True)
    reported_by_name = serializers.CharField(
        source="reported_by.get_full_name", read_only=True
    )
    severity_display = serializers.CharField(
        source="get_severity_display", read_only=True
    )

    class Meta:
        model = Incident
        fields = [
            "id",
            "vehicle",
            "vehicle_info",
            "reservation",
            "description",
            "severity",
            "severity_display",
            "occurred_at",
            "location",
            "reported_by",
            "reported_by_name",
            "photos",
            "resolved",
            "resolution_notes",
            "created_at",
        ]
        read_only_fields = ["reported_by"]

    def create(self, validated_data):
        """Adiciona automaticamente quem reportou"""
        request = self.context.get("request")
        if request and request.user and request.user.is_authenticated:
            validated_data["reported_by"] = request.user
        return super().create(validated_data)



class RegisterSerializer(serializers.ModelSerializer):
    """Serializer para registro de novos usuários"""

    email = serializers.EmailField(
        required=True, validators=[UniqueValidator(queryset=User.objects.all())]
    )
    password = serializers.CharField(
        write_only=True, required=True, validators=[validate_password]
    )
    password2 = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = (
            "username",
            "password",
            "password2",
            "email",
            "first_name",
            "last_name",
        )
        extra_kwargs = {
            "first_name": {"required": True},
            "last_name": {"required": True},
        }

    def validate(self, attrs):
        if attrs["password"] != attrs["password2"]:
            raise serializers.ValidationError({"password": "As senhas não coincidem."})
        return attrs

    def create(self, validated_data):
        validated_data.pop("password2")
        user = User.objects.create_user(**validated_data)
        return user


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer para mudança de senha"""

    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, validators=[validate_password])
    new_password2 = serializers.CharField(required=True)

    def validate(self, attrs):
        if attrs["new_password"] != attrs["new_password2"]:
            raise serializers.ValidationError(
                {"new_password": "As senhas não coincidem."}
            )
        return attrs


class LoginSerializer(serializers.Serializer):
    """Serializer para login"""

    username = serializers.CharField(required=True)
    password = serializers.CharField(required=True, write_only=True)
