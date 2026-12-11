from rest_framework import permissions


class IsOrganizer(permissions.BasePermission):
    """
    Custom permission to only allow organizers to access certain views.
    """

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (request.user.is_organizer or request.user.is_staff)
        )


class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Object-level permission to only allow owners of an object or admins to edit
    or delete it. Assumes the model instance has an `organizer` or `user` attribute.
    """

    def has_object_permission(self, request, view, obj):
        # Check if the user is the owner of the object or an admin
        if not (request.user and request.user.is_authenticated):
            return False

        if request.user.is_staff or request.user.is_admin:
            return True

        owner = getattr(obj, "organizer", None) or getattr(obj, "user", None)
        return owner == request.user
