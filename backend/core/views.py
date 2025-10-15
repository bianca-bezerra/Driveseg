from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from .models import Car, Reservation, Maintenance, Incident
from rest_framework.decorators import api_view, permission_classes
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from rest_framework import generics
from rest_framework.permissions import AllowAny
from .permissions import IsCoordinatorOrAdmin

from .serializers import (
    CarSerializer,
    ReservationListSerializer,
    ReservationDetailSerializer,
    MaintenanceSerializer,
    IncidentSerializer,
    RegisterSerializer,
    ChangePasswordSerializer,
    LoginSerializer,
    UserSerializer,
)


class RegisterView(generics.CreateAPIView):
    """View para registro de novos usuários"""

    queryset = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        token, created = Token.objects.get_or_create(user=user)

        return Response(
            {
                "user": UserSerializer(user).data,
                "token": token.key,
                "message": "Usuário criado com sucesso!",
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(generics.GenericAPIView):
    """View para login"""

    permission_classes = [AllowAny]
    serializer_class = LoginSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data["username"]
        password = serializer.validated_data["password"]

        user = authenticate(username=username, password=password)

        if user is not None:
            token, created = Token.objects.get_or_create(user=user)
            return Response(
                {
                    "user": UserSerializer(user).data,
                    "token": token.key,
                    "message": "Login realizado com sucesso!",
                }
            )
        else:
            return Response(
                {"error": "Credenciais inválidas"}, status=status.HTTP_401_UNAUTHORIZED
            )


class LogoutView(generics.GenericAPIView):
    """View para logout"""

    permission_classes = [IsAuthenticated]
    serializer_class = None

    def post(self, request):
        try:

            request.user.auth_token.delete()
            return Response(
                {"message": "Logout realizado com sucesso!"}, status=status.HTTP_200_OK
            )
        except Exception as e:
            return Response(
                {"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class ChangePasswordView(generics.UpdateAPIView):
    """View para mudança de senha"""

    serializer_class = ChangePasswordSerializer
    permission_classes = [IsAuthenticated]

    def update(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user

        if not user.check_password(serializer.validated_data["old_password"]):
            return Response(
                {"old_password": "Senha antiga incorreta."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.set_password(serializer.validated_data["new_password"])
        user.save()

        return Response(
            {"message": "Senha alterada com sucesso!"}, status=status.HTTP_200_OK
        )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def user_profile(request):
    """Retorna dados do usuário logado"""
    serializer = UserSerializer(request.user)
    return Response(serializer.data)


@api_view(["PUT"])
@permission_classes([IsAuthenticated])
def update_profile(request):
    """Atualiza dados do usuário logado"""
    user = request.user
    serializer = UserSerializer(user, data=request.data, partial=True)

    if serializer.is_valid():
        serializer.save()
        return Response(
            {"message": "Perfil atualizado com sucesso!", "user": serializer.data}
        )

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CarViewSet(viewsets.ModelViewSet):
    queryset = Car.objects.all()
    serializer_class = CarSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["available", "year"]
    search_fields = ["plate", "model"]
    ordering_fields = ["plate", "model", "year"]

    @action(detail=False, methods=["get"])
    def available(self, request):
        """Lista veículos disponíveis"""
        cars = self.queryset.filter(available=True)
        serializer = self.get_serializer(cars, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["get"])
    def availability(self, request, pk=None):
        """Verifica disponibilidade do veículo em um período"""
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


class ReservationViewSet(viewsets.ModelViewSet):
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
        """Filtros adicionais"""
        queryset = super().get_queryset()
        user = self.request.user

        if not user.is_staff:
            queryset = queryset.filter(driver=user)

        start_date = self.request.query_params.get("start_date")
        end_date = self.request.query_params.get("end_date")

        if start_date:
            queryset = queryset.filter(start_time__gte=start_date)
        if end_date:
            queryset = queryset.filter(end_time__lte=end_date)

        return queryset

    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsAuthenticated, IsCoordinatorOrAdmin],
    )
    def approve(self, request, pk=None):
        """Aprova uma reserva e sincroniza com Google Calendar"""
        reservation = self.get_object()

        if reservation.approved:
            return Response(
                {"error": "Reserva já aprovada"}, status=status.HTTP_400_BAD_REQUEST
            )

        reservation.approved = True
        reservation.approved_at = timezone.now()
        reservation.approved_by = request.user
        reservation.status = "approved"
        reservation._approved_by_user = request.user
        reservation.save()

        serializer = self.get_serializer(reservation)
        return Response(
            {
                "message": "Reserva aprovada e sincronizada com Google Calendar",
                "reservation": serializer.data,
            }
        )

    @action(detail=True, methods=["post"])
    def start_trip(self, request, pk=None):
        """Inicia a viagem"""
        reservation = self.get_object()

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
        """Finaliza a viagem"""
        reservation = self.get_object()
        reservation.status = "completed"
        reservation.save()
        reservation.vehicle.save()

        return Response({"message": "Viagem finalizada"})

    @action(detail=False, methods=["get"])
    def my_reservations(self, request):
        """Lista reservas do usuário logado"""
        reservations = self.queryset.filter(driver=request.user)
        serializer = self.get_serializer(reservations, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def pending(self, request):
        """Lista reservas pendentes de aprovação"""
        if not request.user.is_staff:
            return Response(
                {"error": "Sem permissão"}, status=status.HTTP_403_FORBIDDEN
            )

        reservations = self.queryset.filter(approved=False, status="pending")
        serializer = self.get_serializer(reservations, many=True)
        return Response(serializer.data)


class MaintenanceViewSet(viewsets.ModelViewSet):
    queryset = Maintenance.objects.select_related("vehicle")
    serializer_class = MaintenanceSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ["vehicle", "type"]
    ordering_fields = ["performed_at", "created_at"]
    ordering = ["-performed_at"]

    @action(detail=False, methods=["get"])
    def upcoming(self, request):
        """Lista manutenções futuras agendadas"""
        maintenances = self.queryset.filter(
            next_maintenance_date__gte=timezone.now().date()
        ).order_by("next_maintenance_date")

        serializer = self.get_serializer(maintenances, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def by_vehicle(self, request):
        """Histórico de manutenção por veículo"""
        vehicle_id = request.query_params.get("vehicle_id")

        if not vehicle_id:
            return Response(
                {"error": "vehicle_id é obrigatório"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        maintenances = self.queryset.filter(vehicle_id=vehicle_id)
        serializer = self.get_serializer(maintenances, many=True)
        return Response(serializer.data)


class IncidentViewSet(viewsets.ModelViewSet):
    queryset = Incident.objects.select_related("vehicle", "reported_by", "reservation")
    serializer_class = IncidentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ["vehicle", "severity", "resolved"]
    ordering_fields = ["occurred_at", "created_at"]
    ordering = ["-occurred_at"]

    @action(detail=True, methods=["post"], permission_classes=[IsAdminUser])
    def resolve(self, request, pk=None):
        """Marca ocorrência como resolvida"""
        incident = self.get_object()
        resolution_notes = request.data.get("resolution_notes", "")

        incident.resolved = True
        incident.resolution_notes = resolution_notes
        incident.save()

        serializer = self.get_serializer(incident)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def unresolved(self, request):
        """Lista ocorrências não resolvidas"""
        incidents = self.queryset.filter(resolved=False)
        serializer = self.get_serializer(incidents, many=True)
        return Response(serializer.data)
