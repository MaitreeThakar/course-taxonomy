"""
Permissions for the course_taxonomy API.
"""
from opaque_keys import InvalidKeyError
from opaque_keys.edx.keys import CourseKey
from rest_framework.permissions import SAFE_METHODS, BasePermission


class CanEditCourseTaxonomy(BasePermission):
    """
    Anyone logged in can read. Only admins and people with Studio write
    access to the course can change its taxonomy.
    """

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False

        if request.method in SAFE_METHODS:
            return True

        if user.is_staff or user.is_superuser:
            return True

        try:
            course_key = CourseKey.from_string(view.kwargs.get('course_id', ''))
        except InvalidKeyError:
            return False

        # Imported here so this module can load before the platform's apps are ready.
        from common.djangoapps.student.auth import has_studio_write_access  # pylint: disable=import-outside-toplevel

        return has_studio_write_access(user, course_key)
