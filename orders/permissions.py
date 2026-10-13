from rest_framework import permissions

class IsOperatorOrCourier(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        is_staff_or_admin = request.user.is_superuser or request.user.is_staff
        is_role_assigned = request.user.groups.filter(name__in=['Operator','Kuryer']).exists()

        return is_staff_or_admin or is_role_assigned

    def has_object_permission(self, request, view, obj):
        if request.user.is_superuser or request.user.is_staff:
            return True
        if request.user.groups.filter(name="Kuryer").exists():
            return obj.counter == request.user

        if request.user.groups.filter(name="Operator").exists():
            return True

        return False