"""Shared permission classes for the API."""
from rest_framework import permissions


class IsOwner(permissions.BasePermission):
    """
    Object-level permission: only the owner can access.
    Expects the object to have an `owner` or `owner_id` attribute,
    or a `portfolio.owner` relation.
    """

    def has_object_permission(self, request, view, obj):
        # Direct owner field
        if hasattr(obj, "owner_id"):
            return obj.owner_id == request.user.id
        if hasattr(obj, "owner"):
            return obj.owner == request.user
        # Nested via portfolio
        if hasattr(obj, "portfolio"):
            return obj.portfolio.owner_id == request.user.id
        return False


class IsOwnerOrReadOnly(permissions.BasePermission):
    """Allow read for anyone, write only for owner."""

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        if hasattr(obj, "owner_id"):
            return obj.owner_id == request.user.id
        if hasattr(obj, "owner"):
            return obj.owner == request.user
        return False
