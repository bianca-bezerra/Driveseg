# serializers.py
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Car, Reservation, Maintenance, Incident, UserProfile
from django.contrib.auth.password_validation import validate_password
from rest_framework.validators import UniqueValidator


# ==================== USER SERIALIZERS ====================

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['role']


class UserSerializer(serializers.ModelSerializer):
    """Serializer completo de usuário com role e profile"""
    full_name = serializers.SerializerMethodField()
    role = serializers.CharField(source="profile.role", read_only=True)
    profile = UserProfileSerializer(read_only=True)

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
            "is_staff",
            "profile",
        ]
        read_only_fields = ["id", "is_staff"]

    def get_full_name(self, obj):
        full_name = obj.get_full_name()
        return full_name.strip() if full_name.strip() else obj.username


class DriverSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listar motoristas"""
    full_name = serializers.SerializerMethodField()
    role = serializers.CharField(source="profile.role", read_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "full_name", "first_name", "last_name", "role"]
        read_only_fields = ["id", "username", "full_name", "role"]

    def get_full_name(self, obj):
        full_name = obj.get_full_name()
        return full_name.strip() if full_name.strip() else obj.username


# ==================== CAR SERIALIZERS ====================

class CarSerializer(serializers.ModelSerializer):
    """Serializer completo de veículo com fotos e disponibilidade"""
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
        """Total de reservas aprovadas do veículo"""
        return obj.reservation_set.filter(approved=True).count()

    def get_photos(self, obj):
        """Retorna URLs completas de todas as fotos disponíveis"""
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


class CarSimpleSerializer(serializers.ModelSerializer):
    """Serializer simples de veículo para listagens"""
    class Meta:
        model = Car
        fields = ["id", "plate", "model", "year", "color", "available"]


# ==================== RESERVATION SERIALIZERS ====================

class ReservationListSerializer(serializers.ModelSerializer):
    """Serializer para listagem de reservas - COMPLETO para o frontend"""
    # Informações do motorista
    driver_id = serializers.IntegerField(source="driver.id", read_only=True)
    driver_name = serializers.SerializerMethodField()
    driver_username = serializers.CharField(source="driver.username", read_only=True)
    
    # Informações do veículo
    vehicle_id = serializers.IntegerField(source="vehicle.id", read_only=True)
    vehicle_name = serializers.SerializerMethodField()
    vehicle_plate = serializers.CharField(source="vehicle.plate", read_only=True)
    
    # Status e aprovação
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    approved_by_id = serializers.IntegerField(source="approved_by.id", read_only=True, allow_null=True)
    approved_by_name = serializers.SerializerMethodField()
    
    # Extras
    duration_hours = serializers.FloatField(read_only=True)

    class Meta:
        model = Reservation
        fields = [
            "id",
            # Veículo
            "vehicle",
            "vehicle_id",
            "vehicle_name",
            "vehicle_plate",
            # Motorista
            "driver",
            "driver_id",
            "driver_name",
            "driver_username",
            # Datas e horários
            "start_time",
            "end_time",
            "duration_hours",
            # Informações da reserva
            "destination",
            "purpose",
            # Status e aprovação
            "status",
            "status_display",
            "approved",
            "approved_by",
            "approved_by_id",
            "approved_by_name",
            "approved_at",
            "rejection_reason",
            # Metadados
            "created_at",
            "updated_at",
            "google_calendar_event_id",
        ]
        read_only_fields = [
            "approved_by",
            "approved_at",
            "created_at",
            "updated_at",
            "google_calendar_event_id",
            "duration_hours",
        ]

    def get_driver_name(self, obj):
        full_name = obj.driver.get_full_name()
        return full_name.strip() if full_name.strip() else obj.driver.username

    def get_vehicle_name(self, obj):
        return f"{obj.vehicle.plate} - {obj.vehicle.model}"

    def get_approved_by_name(self, obj):
        if obj.approved_by:
            full_name = obj.approved_by.get_full_name()
            return full_name.strip() if full_name.strip() else obj.approved_by.username
        return None


class ReservationDetailSerializer(serializers.ModelSerializer):
    """Serializer detalhado de reserva com objetos aninhados"""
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
            "driver",
            "approved_by",
           
            "vehicle_id",
            "driver_id",
      
            "start_time",
            "end_time",
            "duration_hours",
            # Informações
            "destination",
            "purpose",
            # Status
            "status",
            "approved",
            "approved_at",
            "rejection_reason",
            # Metadados
            "created_at",
            "updated_at",
            "google_calendar_event_id",
        ]
        read_only_fields = [
            "approved_by",
            "approved_at",
            "created_at",
            "updated_at",
            "google_calendar_event_id",
            "duration_hours",
        ]

    def validate(self, data):
        """Validações customizadas"""
        start_time = data.get("start_time")
        end_time = data.get("end_time")
        vehicle_id = data.get("vehicle_id")

        # Validação de datas
        if end_time and start_time and end_time <= start_time:
            raise serializers.ValidationError(
                {"end_time": "A data de término deve ser posterior à data de início."}
            )

        # Validação de disponibilidade do veículo
        if vehicle_id and start_time and end_time:
            try:
                vehicle = Car.objects.get(id=vehicle_id)
                exclude_id = self.instance.id if self.instance else None

                if not vehicle.is_available_for_period(start_time, end_time, exclude_id):
                    raise serializers.ValidationError(
                        {"vehicle": "Veículo já reservado para este período."}
                    )
            except Car.DoesNotExist:
                raise serializers.ValidationError(
                    {"vehicle_id": "Veículo não encontrado."}
                )

        return data

    def create(self, validated_data):
        """Cria a reserva com lógica de permissões"""
        request = self.context.get("request")
        user = request.user if request else None

        # Define o motorista
        if "driver_id" not in validated_data:
            if user and user.is_authenticated:
                validated_data["driver_id"] = user.id
            else:
                raise serializers.ValidationError(
                    {"driver_id": "É necessário especificar um motorista."}
                )
        else:
            # Verifica permissão para criar reserva para outro usuário
            if user and user.is_authenticated:
                user_role = (
                    getattr(user.profile, "role", "motorista")
                    if hasattr(user, "profile")
                    else "motorista"
                )

                if validated_data["driver_id"] != user.id:
                    if user_role not in ["admin", "coordenador"] and not user.is_staff:
                        raise serializers.ValidationError(
                            {"driver_id": "Você não tem permissão para criar reservas para outros usuários."}
                        )

        # Status inicial sempre pending
        validated_data["status"] = "pending"
        validated_data["approved"] = False

        return super().create(validated_data)


class ReservationCreateSerializer(serializers.ModelSerializer):
    """Serializer específico para criação de reservas (mais simples)"""
    
    class Meta:
        model = Reservation
        fields = [
            "vehicle",
            "start_time",
            "end_time",
            "destination",
            "purpose",
        ]

    def validate(self, data):
        """Validação na criação"""
        from django.utils import timezone

        if data["end_time"] <= data["start_time"]:
            raise serializers.ValidationError(
                {"end_time": "A data de término deve ser posterior à data de início."}
            )

        if data["start_time"] < timezone.now():
            raise serializers.ValidationError(
                {"start_time": "Não é possível criar reservas para datas passadas."}
            )

        # Verifica disponibilidade do veículo
        vehicle = data["vehicle"]
        if not vehicle.is_available_for_period(data["start_time"], data["end_time"]):
            raise serializers.ValidationError(
                {"vehicle": "Veículo já reservado para este período."}
            )

        return data

    def create(self, validated_data):
        """Cria a reserva com o motorista atual"""
        request = self.context.get("request")
        if request and request.user and request.user.is_authenticated:
            validated_data["driver"] = request.user
            validated_data["status"] = "pending"
            validated_data["approved"] = False
        else:
            raise serializers.ValidationError(
                {"driver": "Usuário não autenticado."}
            )

        return super().create(validated_data)


# ==================== MAINTENANCE SERIALIZERS ====================

class MaintenanceSerializer(serializers.ModelSerializer):
    """Serializer de manutenção"""
    vehicle_info = serializers.CharField(source="vehicle.__str__", read_only=True)
    vehicle_plate = serializers.CharField(source="vehicle.plate", read_only=True)
    type_display = serializers.CharField(source="get_type_display", read_only=True)

    class Meta:
        model = Maintenance
        fields = [
            "id",
            "vehicle",
            "vehicle_info",
            "vehicle_plate",
            "type",
            "type_display",
            "description",
            "cost",
            "performed_at",
            "performed_by",
            "next_maintenance_date",
            "created_at",
        ]
        read_only_fields = ["created_at"]


# ==================== INCIDENT SERIALIZERS ====================

class IncidentSerializer(serializers.ModelSerializer):
    """Serializer de ocorrências"""
    vehicle_info = serializers.CharField(source="vehicle.__str__", read_only=True)
    vehicle_plate = serializers.CharField(source="vehicle.plate", read_only=True)
    reservation_info = serializers.CharField(source="reservation.__str__", read_only=True, allow_null=True)
    reported_by_name = serializers.SerializerMethodField()
    severity_display = serializers.CharField(source="get_severity_display", read_only=True)

    class Meta:
        model = Incident
        fields = [
            "id",
            "vehicle",
            "vehicle_info",
            "vehicle_plate",
            "reservation",
            "reservation_info",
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
        read_only_fields = ["reported_by", "created_at"]

    def get_reported_by_name(self, obj):
        if obj.reported_by:
            full_name = obj.reported_by.get_full_name()
            return full_name.strip() if full_name.strip() else obj.reported_by.username
        return None

    def create(self, validated_data):
        """Adiciona automaticamente quem reportou"""
        request = self.context.get("request")
        if request and request.user and request.user.is_authenticated:
            validated_data["reported_by"] = request.user
        return super().create(validated_data)


# ==================== AUTH SERIALIZERS ====================

class RegisterSerializer(serializers.ModelSerializer):
    """Serializer para registro de novos usuários"""
    email = serializers.EmailField(
        required=True, 
        validators=[UniqueValidator(queryset=User.objects.all())]
    )
    password = serializers.CharField(
        write_only=True, 
        required=True, 
        validators=[validate_password]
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
            raise serializers.ValidationError(
                {"password": "As senhas não coincidem."}
            )
        return attrs

    def create(self, validated_data):
        validated_data.pop("password2")
        user = User.objects.create_user(**validated_data)
        
        # Cria o profile automaticamente se não existir
        if not hasattr(user, 'profile'):
            UserProfile.objects.create(user=user, role='motorista')
        
        return user


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer para mudança de senha"""
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(
        required=True, 
        validators=[validate_password]
    )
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