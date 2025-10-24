from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.contrib.auth.models import User
from .models import Car, Reservation, Maintenance, Incident, UserProfile
from .permissions import IsCoordinatorOrAdmin, IsOwnerOrCoordinator
from rest_framework_simplejwt.tokens import RefreshToken, TokenError
from .serializers import RegisterSerializer, UserSerializer, ChangePasswordSerializer

from .serializers import (
    CarSerializer,
    ReservationListSerializer,
    ReservationDetailSerializer,
    MaintenanceSerializer,
    IncidentSerializer,
    DriverSerializer,
    RegisterSerializer,
    ChangePasswordSerializer,
    UserSerializer,
)
from drf_spectacular.utils import extend_schema, OpenApiExample
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate

class AuthViewSet(viewsets.ViewSet):
    """
    Endpoints de autenticação e gerenciamento de usuário
    """

    permission_classes = [AllowAny]

    @extend_schema(
        request=RegisterSerializer,
        responses={201: UserSerializer},
        examples=[OpenApiExample(
            'Exemplo Register',
            value={
                "username": "usuario123",
                "password": "senha123",
                "password2": "senha123",
                "email": "usuario@email.com",
                "first_name": "Nome",
                "last_name": "Sobrenome"
            }
        )]
    )
    @action(detail=False, methods=["post"], permission_classes=[AllowAny])
    def register(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        return Response({
            "user": UserSerializer(user).data,
            "message": "Usuário criado com sucesso!",
        }, status=status.HTTP_201_CREATED)

    @extend_schema(
        request=dict,
        responses={200: dict},
        examples=[OpenApiExample(
            'Exemplo Login',
            value={
                "username": "usuario123",
                "password": "senha123"
            }
        )]
    )
    @action(detail=False, methods=["post"], permission_classes=[AllowAny])
    def login(self, request):
        username = request.data.get("username")
        password = request.data.get("password")
        user = authenticate(request, username=username, password=password)
        if user is None:
            return Response({"error": "Credenciais inválidas"}, status=status.HTTP_401_UNAUTHORIZED)

        refresh = RefreshToken.for_user(user)
        return Response({
            "username": str(username),
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        })

    @extend_schema(
        request=None,
        responses={200: UserSerializer}
    )
    @action(detail=False, methods=["get"], permission_classes=[IsAuthenticated])
    def me(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    @extend_schema(
        request=ChangePasswordSerializer,
        responses={200: dict},
        examples=[OpenApiExample(
            'Exemplo Change Password',
            value={
                "old_password": "senha123",
                "new_password": "novaSenha123",
                "new_password2": "novaSenha123"
            }
        )]
    )
    @action(detail=False, methods=["put"], permission_classes=[IsAuthenticated])
    def change_password(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        if not user.check_password(serializer.validated_data["old_password"]):
            return Response({"error": "Senha antiga incorreta"}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(serializer.validated_data["new_password"])
        user.save()
        return Response({"message": "Senha alterada com sucesso!"})

    @extend_schema(
        request=None,
        responses={200: dict}
    )
    @action(detail=False, methods=["post"], permission_classes=[IsAuthenticated])
    def logout(self, request):
        return Response({
            "message": "Logout realizado com sucesso!",
            "info": "Remova os tokens do armazenamento local. Eles expirarão naturalmente."
        })

    @extend_schema(
        request=dict,
        responses={200: dict},
        examples=[OpenApiExample(
            'Exemplo Refresh',
            value={"refresh": "<jwt_refresh_token>"}
        )]
    )
    @action(detail=False, methods=["post"], permission_classes=[AllowAny])
    def refresh(self, request):
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return Response({"error": "refresh token obrigatório"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            refresh = RefreshToken(refresh_token)
            # gera novo access token
            access = str(refresh.access_token)
            # rotaciona o refresh token
            refresh.set_jti()
            refresh_token_new = str(refresh)
            return Response({
                "access": access,
                "refresh": refresh_token_new
            })
        except Exception:
            return Response({"error": "refresh token inválido"}, status=status.HTTP_400_BAD_REQUEST)


class DriverViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet para listar motoristas.
    Apenas leitura (GET).
    
    Endpoints:
    - GET /api/drivers/ - Lista todos os motoristas
    - GET /api/drivers/{id}/ - Detalhe de um motorista
    - GET /api/drivers/all_users/ - Lista todos os usuários (admin/coordenador)
    """

    serializer_class = DriverSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["username", "first_name", "last_name"]
    ordering_fields = ["username", "first_name", "last_name"]
    ordering = ["first_name"]

    def get_queryset(self):
        """Retorna todos os usuários que tem perfil de motorista"""
        return User.objects.filter(profile__role="motorista").select_related("profile")

    @action(detail=False, methods=["get"], permission_classes=[IsCoordinatorOrAdmin])
    def all_users(self, request):
        """
        Endpoint para listar TODOS os usuários (APENAS admin/coordenador).
        GET /api/drivers/all_users/
        """
        users = User.objects.all().select_related("profile")
        serializer = self.get_serializer(users, many=True)
        return Response(serializer.data)


class CarViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gerenciar veículos
    
    Endpoints:
    - GET /api/cars/ - Lista todos os veículos
    - POST /api/cars/ - Cria novo veículo (admin/coordenador)
    - GET /api/cars/{id}/ - Detalhe de um veículo
    - PUT/PATCH /api/cars/{id}/ - Atualiza veículo (admin/coordenador)
    - DELETE /api/cars/{id}/ - Remove veículo (admin/coordenador)
    - GET /api/cars/available/ - Lista veículos disponíveis
    - GET /api/cars/{id}/availability/ - Verifica disponibilidade em período
    - POST /api/cars/{id}/upload_photo/ - Upload de foto (admin/coordenador)
    - DELETE /api/cars/{id}/delete_photo/ - Remove foto (admin/coordenador)
    """

    queryset = Car.objects.all()
    serializer_class = CarSerializer
    parser_classes = (MultiPartParser, FormParser)
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["available", "year"]
    search_fields = ["plate", "model"]
    ordering_fields = ["plate", "model", "year"]

    def get_permissions(self):
        """
        Define permissões por ação:
        - list, retrieve, available, availability: Qualquer um autenticado
        - create, update, partial_update, destroy, upload_photo, delete_photo: Apenas admin/coordenador
        """
        if self.action in ["list", "retrieve", "available", "availability"]:
            permission_classes = [IsAuthenticated]
        else:
            permission_classes = [IsCoordinatorOrAdmin]
        return [permission() for permission in permission_classes]

    @action(detail=False, methods=["get"])
    def available(self, request):
        """
        Lista veículos disponíveis
        GET /api/cars/available/
        """
        cars = self.queryset.filter(available=True)
        serializer = self.get_serializer(cars, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["get"])
    def availability(self, request, pk=None):
        """
        Verifica disponibilidade do veículo em um período
        GET /api/cars/{id}/availability/?start_time=2024-01-01T10:00:00Z&end_time=2024-01-01T18:00:00Z
        """
        car = self.get_object()
        start_time = request.query_params.get("start_time")
        end_time = request.query_params.get("end_time")

        if not start_time or not end_time:
            return Response(
                {"error": "start_time e end_time são obrigatórios"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        from django.utils.dateparse import parse_datetime

        start = parse_datetime(start_time)
        end = parse_datetime(end_time)

        is_available = car.is_available_for_period(start, end)

        return Response({"available": is_available, "vehicle": CarSerializer(car).data})

    @action(detail=True, methods=["post"], parser_classes=[MultiPartParser, FormParser])
    def upload_photo(self, request, pk=None):
        """
        Upload de foto específica do carro (APENAS admin/coordenador)
        POST /api/cars/{id}/upload_photo/
        Body (form-data):
            photo_type: main|front|back|left|right|interior
            file: <arquivo_imagem>
        """
        car = self.get_object()
        photo_type = request.data.get("photo_type")
        photo_file = request.FILES.get("file")

        if not photo_type or not photo_file:
            return Response(
                {"error": "photo_type e file são obrigatórios"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        valid_types = ["main", "front", "back", "left", "right", "interior"]
        if photo_type not in valid_types:
            return Response(
                {"error": f"photo_type deve ser um de: {', '.join(valid_types)}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        field_name = f"photo_{photo_type}"
        old_photo = getattr(car, field_name)
        if old_photo:
            old_photo.delete(save=False)

        setattr(car, field_name, photo_file)
        car.save()

        serializer = self.get_serializer(car)
        return Response(
            {
                "message": f"Foto {photo_type} atualizada com sucesso",
                "car": serializer.data,
            }
        )

    @action(detail=True, methods=["delete"])
    def delete_photo(self, request, pk=None):
        """
        Remove uma foto específica (APENAS admin/coordenador)
        DELETE /api/cars/{id}/delete_photo/?photo_type=main
        """
        car = self.get_object()
        photo_type = request.query_params.get("photo_type")

        if not photo_type:
            return Response(
                {"error": "photo_type é obrigatório"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        field_name = f"photo_{photo_type}"
        photo = getattr(car, field_name, None)

        if photo:
            photo.delete(save=True)
            return Response({"message": f"Foto {photo_type} removida com sucesso"})

        return Response(
            {"error": "Foto não encontrada"}, status=status.HTTP_404_NOT_FOUND
        )


class ReservationViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gerenciar reservas
    
    Endpoints:
    - GET /api/reservations/ - Lista reservas (motorista vê apenas suas)
    - POST /api/reservations/ - Cria nova reserva
    - GET /api/reservations/{id}/ - Detalhe de uma reserva
    - PUT/PATCH /api/reservations/{id}/ - Atualiza reserva (dono ou admin/coordenador)
    - DELETE /api/reservations/{id}/ - Remove reserva (dono ou admin/coordenador)
    - POST /api/reservations/{id}/approve/ - Aprova reserva (admin/coordenador)
    - POST /api/reservations/{id}/start_trip/ - Inicia viagem (motorista)
    - POST /api/reservations/{id}/complete_trip/ - Finaliza viagem (motorista)
    """

    queryset = Reservation.objects.select_related("vehicle", "driver", "approved_by")
    permission_classes = [IsAuthenticated]
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["approved", "status", "vehicle", "driver"]
    search_fields = ["destination", "vehicle__plate"]
    ordering_fields = ["start_time", "created_at"]
    ordering = ["-created_at"]

    def get_serializer_class(self):
        if self.action == "list":
            return ReservationListSerializer
        return ReservationDetailSerializer

    def get_queryset(self):
        """
        Filtros adicionais + Lógica de permissão:
        - Motoristas: veem apenas suas reservas
        - Coordenador/Admin: veem todas
        """
        queryset = super().get_queryset()
        user = self.request.user

        # Se for motorista, só vê suas reservas
        if hasattr(user, "profile") and user.profile.role == "motorista":
            queryset = queryset.filter(driver=user)

        start_date = self.request.query_params.get("start_date")
        end_date = self.request.query_params.get("end_date")

        if start_date:
            queryset = queryset.filter(start_time__gte=start_date)
        if end_date:
            queryset = queryset.filter(end_time__lte=end_date)

        return queryset

    def get_permissions(self):
        """
        Define permissões por ação:
        - approve: Apenas coordenador/admin
        - update, partial_update, destroy: Dono da reserva OU coordenador/admin
        - Resto: Autenticado
        """
        if self.action == "approve":
            permission_classes = [IsCoordinatorOrAdmin]
        elif self.action in ["update", "partial_update", "destroy"]:
            permission_classes = [IsOwnerOrCoordinator]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]

    @action(detail=True, methods=["post"], permission_classes=[IsCoordinatorOrAdmin])
    def approve(self, request, pk=None):
        """
        Aprova uma reserva (APENAS coordenador/admin)
        POST /api/reservations/{id}/approve/
        """
        reservation = self.get_object()

        if reservation.approved:
            return Response(
                {"error": "Reserva já aprovada"}, status=status.HTTP_400_BAD_REQUEST
            )

        reservation.approved = True
        reservation.approved_at = timezone.now()
        reservation.status = "approved"
        reservation.approved_by = request.user
        reservation.save()

        serializer = self.get_serializer(reservation)
        return Response(
            {
                "message": "Reserva aprovada com sucesso",
                "reservation": serializer.data,
            }
        )

    @action(detail=True, methods=["post"])
    def start_trip(self, request, pk=None):
        """
        Inicia a viagem (apenas o motorista da reserva)
        POST /api/reservations/{id}/start_trip/
        """
        reservation = self.get_object()

        if reservation.driver != request.user:
            return Response(
                {"error": "Apenas o motorista pode iniciar a viagem"},
                status=status.HTTP_403_FORBIDDEN,
            )

        if reservation.status != "approved":
            return Response(
                {"error": "Reserva não está aprovada"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        reservation.status = "in_progress"
        reservation.save()

        return Response({"message": "Viagem iniciada"})

    @action(detail=True, methods=["post"])
    def complete_trip(self, request, pk=None):
        """
        Finaliza a viagem (apenas o motorista da reserva)
        POST /api/reservations/{id}/complete_trip/
        """
        reservation = self.get_object()

        # Verifica se é o motorista da reserva
        if reservation.driver != request.user:
            return Response(
                {"error": "Apenas o motorista pode finalizar a viagem"},
                status=status.HTTP_403_FORBIDDEN,
            )

        reservation.status = "completed"
        reservation.save()
        reservation.vehicle.save()

        return Response({"message": "Viagem finalizada"})


# ==================== MAINTENANCE ====================


class MaintenanceViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gerenciar manutenções
    
    Endpoints:
    - GET /api/maintenances/ - Lista todas as manutenções
    - POST /api/maintenances/ - Cria nova manutenção (admin/coordenador)
    - GET /api/maintenances/{id}/ - Detalhe de uma manutenção
    - PUT/PATCH /api/maintenances/{id}/ - Atualiza manutenção (admin/coordenador)
    - DELETE /api/maintenances/{id}/ - Remove manutenção (admin/coordenador)
    - GET /api/maintenances/upcoming/ - Lista manutenções futuras
    - GET /api/maintenances/by_vehicle/?vehicle_id=1 - Histórico por veículo
    """

    queryset = Maintenance.objects.select_related("vehicle")
    serializer_class = MaintenanceSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ["vehicle", "type"]
    ordering_fields = ["performed_at", "created_at"]
    ordering = ["-performed_at"]

    def get_permissions(self):
        """
        - list, retrieve, upcoming, by_vehicle: Qualquer autenticado
        - create, update, destroy: Apenas coordenador/admin
        """
        if self.action in ["list", "retrieve", "upcoming", "by_vehicle"]:
            permission_classes = [IsAuthenticated]
        else:
            permission_classes = [IsCoordinatorOrAdmin]
        return [permission() for permission in permission_classes]

    @action(detail=False, methods=["get"])
    def upcoming(self, request):
        """
        Lista manutenções futuras agendadas
        GET /api/maintenances/upcoming/
        """
        maintenances = self.queryset.filter(
            next_maintenance_date__gte=timezone.now().date()
        ).order_by("next_maintenance_date")

        serializer = self.get_serializer(maintenances, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def by_vehicle(self, request):
        """
        Histórico de manutenção por veículo
        GET /api/maintenances/by_vehicle/?vehicle_id=1
        """
        vehicle_id = request.query_params.get("vehicle_id")

        if not vehicle_id:
            return Response(
                {"error": "vehicle_id é obrigatório"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        maintenances = self.queryset.filter(vehicle_id=vehicle_id)
        serializer = self.get_serializer(maintenances, many=True)
        return Response(serializer.data)


# ==================== INCIDENTS ====================


class IncidentViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gerenciar ocorrências/incidentes
    
    Endpoints:
    - GET /api/incidents/ - Lista todas as ocorrências
    - POST /api/incidents/ - Cria nova ocorrência (qualquer autenticado)
    - GET /api/incidents/{id}/ - Detalhe de uma ocorrência
    - PUT/PATCH /api/incidents/{id}/ - Atualiza ocorrência (admin/coordenador)
    - DELETE /api/incidents/{id}/ - Remove ocorrência (admin/coordenador)
    - POST /api/incidents/{id}/resolve/ - Resolve ocorrência (admin/coordenador)
    - GET /api/incidents/unresolved/ - Lista ocorrências não resolvidas
    """

    queryset = Incident.objects.select_related("vehicle", "reported_by", "reservation")
    serializer_class = IncidentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ["vehicle", "severity", "resolved"]
    ordering_fields = ["occurred_at", "created_at"]
    ordering = ["-occurred_at"]

    def get_permissions(self):
        """
        - list, retrieve, create, unresolved: Qualquer autenticado
        - resolve, update, destroy: Apenas coordenador/admin
        """
        if self.action in ["list", "retrieve", "create", "unresolved"]:
            permission_classes = [IsAuthenticated]
        else:
            permission_classes = [IsCoordinatorOrAdmin]
        return [permission() for permission in permission_classes]

    @action(detail=True, methods=["post"], permission_classes=[IsCoordinatorOrAdmin])
    def resolve(self, request, pk=None):
        """
        Marca ocorrência como resolvida (APENAS coordenador/admin)
        POST /api/incidents/{id}/resolve/
        Body: {"resolution_notes": "Problema resolvido..."}
        """
        incident = self.get_object()
        resolution_notes = request.data.get("resolution_notes", "")

        incident.resolved = True
        incident.resolution_notes = resolution_notes
        incident.save()

        serializer = self.get_serializer(incident)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def unresolved(self, request):
        """
        Lista ocorrências não resolvidas
        GET /api/incidents/unresolved/
        """
        incidents = self.queryset.filter(resolved=False)
        serializer = self.get_serializer(incidents, many=True)
        return Response(serializer.data)