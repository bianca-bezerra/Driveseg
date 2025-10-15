# permissions.py
from rest_framework.permissions import BasePermission


class IsCoordinatorOrAdmin(BasePermission):
    """
    Permite acesso apenas a coordenadores ou admins.
    """

    def has_permission(self, request, view):
        user = request.user
        if not user.is_authenticated:
            return False

        # Admins e coordenadores podem aprovar
        return (
            getattr(user, "is_staff", False)
            or getattr(user.profile, "role", "") == "coordenador"
        )
