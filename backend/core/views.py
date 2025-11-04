from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.utils import timezone
from django.contrib.auth.models import User
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter, OpenApiResponse
from drf_spectacular.types import OpenApiTypes

from .models import Reservation, Car, Maintenance, Incident, UserProfile
from .serializers import (
    ReservationListSerializer,
    ReservationDetailSerializer,
    ReservationCreateSerializer,
    CarSerializer,
    CarSimpleSerializer,
    MaintenanceSerializer,
    IncidentSerializer,
    UserSerializer,
    DriverSerializer,
    RegisterSerializer,
    LoginSerializer,
    ChangePasswordSerializer,
)
from .permissions import IsCoordinatorOrAdmin, IsOwnerOrCoordinator, IsDriver

class AuthViewSet(viewsets.GenericViewSet):
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer

    @extend_schema(
        summary="Usuário autenticado",
        description="Retorna informações completas do usuário logado",
        tags=['Auth'],
        responses={
            200: UserSerializer,
            401: OpenApiResponse(description='Não autenticado'),
        }
    )
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def me(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    @extend_schema(
        summary="Login",
        description="Autentica um usuário e retorna tokens JWT (access e refresh)",
        tags=['Auth'],
        request=LoginSerializer,
        responses={
            200: {
                'type': 'object',
                'properties': {
                    'access': {'type': 'string'},
                    'refresh': {'type': 'string'},
                    'user': {'type': 'object'}
                }
            },
            400: OpenApiResponse(description='Credenciais inválidas'),
        }
    )
    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def login(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data['username']
        password = serializer.validated_data['password']

        user = authenticate(username=username, password=password)

        if user is None:
            return Response({'error': 'Credenciais inválidas'}, status=status.HTTP_400_BAD_REQUEST)

        if not hasattr(user, 'profile'):
            UserProfile.objects.create(user=user, role='motorista')

        refresh = RefreshToken.for_user(user)

        return Response({
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'user': UserSerializer(user).data
        })

    @extend_schema(
        summary="Logout",
        description="Invalida o refresh token do usuário",
        tags=['Auth'],
        request={
            'application/json': {
                'type': 'object',
                'properties': {
                    'refresh': {'type': 'string'}
                },
                'required': ['refresh']
            }
        },
        responses={
            200: {'type': 'object', 'properties': {'message': {'type': 'string'}}},
            400: OpenApiResponse(description='Refresh token inválido'),
        }
    )
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def logout(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if not refresh_token:
                return Response({'error': 'Refresh token é obrigatório'}, status=status.HTTP_400_BAD_REQUEST)
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({'message': 'Logout realizado com sucesso'})
        except Exception:
            return Response({'error': 'Token inválido'}, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(
        summary="Registrar usuário",
        description="Cria uma nova conta de usuário no sistema",
        tags=['Auth'],
        request=RegisterSerializer,
        responses={
            201: {
                'type': 'object',
                'properties': {
                    'user': {'type': 'object'},
                    'access': {'type': 'string'},
                    'refresh': {'type': 'string'},
                    'message': {'type': 'string'}
                }
            },
            400: OpenApiResponse(description='Dados inválidos'),
        }
    )
    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def register(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        if not hasattr(user, 'profile'):
            UserProfile.objects.create(user=user, role='motorista')

        refresh = RefreshToken.for_user(user)
        return Response({
            'user': UserSerializer(user).data,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'message': 'Usuário criado com sucesso'
        }, status=status.HTTP_201_CREATED)

    @extend_schema(
        summary="Alterar senha",
        description="Permite que o usuário autenticado altere sua senha",
        tags=['Auth'],
        request=ChangePasswordSerializer,
        responses={
            200: {'type': 'object', 'properties': {'message': {'type': 'string'}}},
            400: OpenApiResponse(description='Senha antiga incorreta ou senhas não coincidem'),
        }
    )
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def change_password(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = request.user

        if not user.check_password(serializer.validated_data['old_password']):
            return Response({'error': 'Senha antiga incorreta'}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(serializer.validated_data['new_password'])
        user.save()
        return Response({'message': 'Senha alterada com sucesso'})

    @extend_schema(
        summary="Refresh token",
        description="Gera um novo access token usando o refresh token",
        tags=['Auth'],
        request={
            'application/json': {
                'type': 'object',
                'properties': {'refresh': {'type': 'string'}},
                'required': ['refresh']
            }
        },
        responses={200: {'type': 'object', 'properties': {'access': {'type': 'string'}}},
                   400: OpenApiResponse(description='Refresh token inválido')}
    )
    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def refresh_token(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if not refresh_token:
                return Response({'error': 'Refresh token é obrigatório'}, status=status.HTTP_400_BAD_REQUEST)
            token = RefreshToken(refresh_token)
            return Response({'access': str(token.access_token)})
        except Exception:
            return Response({'error': 'Token inválido ou expirado'}, status=status.HTTP_400_BAD_REQUEST)


@extend_schema_view(
    list=extend_schema(summary="Listar usuários", description="Lista todos os usuários do sistema", tags=['Users']),
    retrieve=extend_schema(summary="Detalhes do usuário", description="Retorna informações detalhadas de um usuário", tags=['Users'])
)
class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.select_related('profile').all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    @extend_schema(tags=['Users'])
    @action(detail=False, methods=['get'])
    def me(self, request):
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)

    @extend_schema(tags=['Users'])
    @action(detail=False, methods=['get'])
    def drivers(self, request):
        drivers = User.objects.filter(profile__role='motorista')
        serializer = DriverSerializer(drivers, many=True, context={'request': request})
        return Response(serializer.data)


@extend_schema_view(
    list=extend_schema(summary="Listar veículos", tags=['Cars']),
    retrieve=extend_schema(summary="Detalhes do veículo", tags=['Cars']),
    create=extend_schema(summary="Criar veículo", tags=['Cars']),
    update=extend_schema(summary="Atualizar veículo", tags=['Cars']),
    partial_update=extend_schema(summary="Atualizar parcialmente veículo", tags=['Cars']),
    destroy=extend_schema(summary="Deletar veículo", tags=['Cars'])
)
class CarViewSet(viewsets.ModelViewSet):
    queryset = Car.objects.all()
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'list':
            return CarSimpleSerializer
        return CarSerializer

    @extend_schema(tags=['Cars'])
    @action(detail=True, methods=['get'])
    def availability(self, request, pk=None):
        car = self.get_object()
        start_time = request.query_params.get('start_time')
        end_time = request.query_params.get('end_time')

        if not start_time or not end_time:
            return Response({'error': 'start_time e end_time são obrigatórios'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            from datetime import datetime
            start = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            end = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
        except ValueError:
            return Response({'error': 'Formato de data inválido. Use ISO 8601'}, status=status.HTTP_400_BAD_REQUEST)

        available = car.is_available_for_period(start, end)
        return Response({'available': available, 'vehicle': CarSerializer(car, context={'request': request}).data})

    @extend_schema(tags=['Cars'])
    @action(detail=False, methods=['get'])
    def available(self, request):
        available_cars = Car.objects.filter(available=True)
        serializer = self.get_serializer(available_cars, many=True)
        return Response(serializer.data)

@extend_schema_view(
    list=extend_schema(summary="Listar reservas", tags=['Reservations']),
    retrieve=extend_schema(summary="Detalhes da reserva", tags=['Reservations']),
    create=extend_schema(summary="Criar reserva", tags=['Reservations']),
    update=extend_schema(summary="Atualizar reserva", tags=['Reservations']),
    partial_update=extend_schema(summary="Atualizar parcialmente reserva", tags=['Reservations']),
    destroy=extend_schema(summary="Deletar reserva", tags=['Reservations'])
)
class ReservationViewSet(viewsets.ModelViewSet):
    queryset = Reservation.objects.select_related('vehicle', 'driver', 'approved_by').all()
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'create':
            return ReservationCreateSerializer
        elif self.action in ['retrieve', 'approve', 'reject']:
            return ReservationDetailSerializer
        return ReservationListSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return self.queryset
        if hasattr(user, 'profile') and user.profile.role in ['coordenador', 'admin']:
            return self.queryset
        return self.queryset.filter(driver=user)

    def perform_create(self, serializer):
        serializer.save(driver=self.request.user, status='pending', approved=False)

    @extend_schema(tags=['Reservations'])
    @action(detail=True, methods=['post'], permission_classes=[IsCoordinatorOrAdmin])
    def approve(self, request, pk=None):
        reservation = self.get_object()
        if reservation.status != 'pending':
            return Response({'error': 'Apenas reservas pendentes podem ser aprovadas'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = ReservationDetailSerializer(reservation, data={
            "vehicle_id": reservation.vehicle.id,
            "start_time": reservation.start_time,
            "end_time": reservation.end_time
        }, partial=True, context={'request': request})
        serializer.is_valid(raise_exception=True)

        reservation.status = 'approved'
        reservation.approved = True
        reservation.approved_at = timezone.now()
        reservation.approved_by = request.user
        reservation.rejection_reason = None
        reservation.save()

        return Response(ReservationListSerializer(reservation, context={'request': request}).data)

    @extend_schema(tags=['Reservations'])
    @action(detail=True, methods=['post'], permission_classes=[IsCoordinatorOrAdmin])
    def reject(self, request, pk=None):
        reservation = self.get_object()
        reason = request.data.get('reason', '').strip()
        if reservation.status != 'pending':
            return Response({'error': 'Apenas reservas pendentes podem ser rejeitadas'}, status=status.HTTP_400_BAD_REQUEST)
        if not reason:
            return Response({'error': 'O motivo da rejeição é obrigatório'}, status=status.HTTP_400_BAD_REQUEST)

        reservation.status = 'cancelled'
        reservation.approved = False
        reservation.rejection_reason = reason
        reservation.save()

        return Response(ReservationListSerializer(reservation, context={'request': request}).data)

    @extend_schema(tags=['Reservations'])
    @action(detail=False, methods=['get'])
    def pending(self, request):
        pending_reservations = self.get_queryset().filter(status='pending')
        serializer = self.get_serializer(pending_reservations, many=True)
        return Response(serializer.data)

    @extend_schema(tags=['Reservations'])
    @action(detail=False, methods=['get'])
    def my_reservations(self, request):
        my_reservations = self.get_queryset().filter(driver=request.user)
        serializer = self.get_serializer(my_reservations, many=True)
        return Response(serializer.data)

    @extend_schema(tags=['Reservations'])
    @action(detail=False, methods=['get'])
    def stats(self, request):
        queryset = self.get_queryset()
        return Response({
            'total': queryset.count(),
            'pending': queryset.filter(status='pending').count(),
            'approved': queryset.filter(status='approved').count(),
            'in_progress': queryset.filter(status='in_progress').count(),
            'completed': queryset.filter(status='completed').count(),
            'cancelled': queryset.filter(status='cancelled').count(),
        })

@extend_schema_view(
    list=extend_schema(summary="Listar manutenções", tags=['Maintenances']),
    retrieve=extend_schema(summary="Detalhes da manutenção", tags=['Maintenances']),
    create=extend_schema(summary="Criar manutenção", tags=['Maintenances']),
    update=extend_schema(summary="Atualizar manutenção", tags=['Maintenances']),
    partial_update=extend_schema(summary="Atualizar parcialmente manutenção", tags=['Maintenances']),
    destroy=extend_schema(summary="Deletar manutenção", tags=['Maintenances'])
)
class MaintenanceViewSet(viewsets.ModelViewSet):
    queryset = Maintenance.objects.select_related('vehicle').all()
    serializer_class = MaintenanceSerializer
    permission_classes = [IsAuthenticated]

    @extend_schema(tags=['Maintenances'])
    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        from datetime import date
        upcoming = self.queryset.filter(next_maintenance_date__gte=date.today()).order_by('next_maintenance_date')
        serializer = self.get_serializer(upcoming, many=True)
        return Response(serializer.data)

    @extend_schema(tags=['Maintenances'])
    @action(detail=False, methods=['get'])
    def by_vehicle(self, request):
        vehicle_id = request.query_params.get('vehicle_id')
        if not vehicle_id:
            return Response({'error': 'vehicle_id é obrigatório'}, status=status.HTTP_400_BAD_REQUEST)
        maintenances = self.queryset.filter(vehicle_id=vehicle_id)
        serializer = self.get_serializer(maintenances, many=True)
        return Response(serializer.data)

@extend_schema_view(
    list=extend_schema(summary="Listar ocorrências", tags=['Incidents']),
    retrieve=extend_schema(summary="Detalhes da ocorrência", tags=['Incidents']),
    create=extend_schema(summary="Criar ocorrência", tags=['Incidents']),
    update=extend_schema(summary="Atualizar ocorrência", tags=['Incidents']),
    partial_update=extend_schema(summary="Atualizar parcialmente ocorrência", tags=['Incidents']),
    destroy=extend_schema(summary="Deletar ocorrência", tags=['Incidents'])
)
class IncidentViewSet(viewsets.ModelViewSet):
    queryset = Incident.objects.select_related('vehicle', 'reservation', 'reported_by').all()
    serializer_class = IncidentSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(reported_by=self.request.user)

    @extend_schema(tags=['Incidents'])
    @action(detail=True, methods=['post'], permission_classes=[IsCoordinatorOrAdmin])
    def resolve(self, request, pk=None):
        incident = self.get_object()
        resolution_notes = request.data.get('resolution_notes', '')
        incident.resolved = True
        incident.resolution_notes = resolution_notes
        incident.save()
        serializer = self.get_serializer(incident)
        return Response(serializer.data)

    @extend_schema(tags=['Incidents'])
    @action(detail=False, methods=['get'])
    def unresolved(self, request):
        unresolved = self.queryset.filter(resolved=False)
        serializer = self.get_serializer(unresolved, many=True)
        return Response(serializer.data)

    @extend_schema(tags=['Incidents'])
    @action(detail=False, methods=['get'])
    def by_severity(self, request):
        severity = request.query_params.get('severity')
        if not severity:
            return Response({'error': 'severity é obrigatório'}, status=status.HTTP_400_BAD_REQUEST)
        if severity not in ['low', 'medium', 'high', 'critical']:
            return Response({'error': 'severity deve ser: low, medium, high ou critical'}, status=status.HTTP_400_BAD_REQUEST)
        incidents = self.queryset.filter(severity=severity)
        serializer = self.get_serializer(incidents, many=True)
        return Response(serializer.data)
