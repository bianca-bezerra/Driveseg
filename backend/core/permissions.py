from rest_framework.permissions import BasePermission


class IsCoordinatorOrAdmin(BasePermission):
    """
    Permite acesso apenas a coordenadores ou admins.
    """

    def has_permission(self, request, view):
        user = request.user
        if not user.is_authenticated:
            return False
        
        return getattr(user, "is_staff", False) or getattr(
            user.profile, "role", ""
        ) in ["coordenador", "admin"]


class IsDriver(BasePermission):
    """
    Permite acesso apenas a motoristas autenticados.
    """

    def has_permission(self, request, view):
        user = request.user
        if not user.is_authenticated:
            return False

        return getattr(user.profile, "role", "") == "motorista" or getattr(
            user, "is_staff", False
        )


class IsOwnerOrCoordinator(BasePermission):
    """
    Permite acesso ao proprietário da reserva ou coordenador/admin.
    """

    def has_object_permission(self, request, view, obj):
        user = request.user
        if not user.is_authenticated:
            return False

        if obj.driver == user:
            return True

        if getattr(user, "is_staff", False):
            return True

        if hasattr(user, "profile"):
            return user.profile.role in ["coordenador", "admin"]

        return False
