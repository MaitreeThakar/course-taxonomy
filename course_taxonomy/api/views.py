"""
API views for course_taxonomy.
"""
from django.shortcuts import get_object_or_404
from edx_rest_framework_extensions.auth.jwt.authentication import JwtAuthentication
from edx_rest_framework_extensions.auth.session.authentication import SessionAuthenticationAllowInactiveUser
from opaque_keys import InvalidKeyError
from opaque_keys.edx.keys import CourseKey
from rest_framework import generics, status
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from course_taxonomy.api.serializers import (
    CategorySerializer,
    CourseTaxonomySerializer,
    DomainSerializer,
    SubCategorySerializer,
)
from course_taxonomy.api.permissions import CanEditCourseTaxonomy
from course_taxonomy.models import Category, CourseTaxonomy, Domain, SubCategory


class TaxonomyAPIMixin:
    """
    Shared authentication and permission settings.
    """
    authentication_classes = (JwtAuthentication, SessionAuthenticationAllowInactiveUser)
    permission_classes = (IsAuthenticated,)


class DomainListView(TaxonomyAPIMixin, generics.ListAPIView):
    """
    List all domains.
    """
    queryset = Domain.objects.all()
    serializer_class = DomainSerializer
    pagination_class = None


class CategoryListView(TaxonomyAPIMixin, generics.ListAPIView):
    """
    List categories. Use ?domain=<id> to list only the categories of one domain.
    """
    serializer_class = CategorySerializer
    pagination_class = None

    def get_queryset(self):
        queryset = Category.objects.all()
        domain = self.request.query_params.get('domain')
        if domain is not None:
            if not domain.isdigit():
                raise ValidationError({'domain': 'Must be a number.'})
            queryset = queryset.filter(domain_id=int(domain))
        return queryset


class SubCategoryListView(TaxonomyAPIMixin, generics.ListAPIView):
    """
    List sub categories. Use ?category=<id> to list only the sub categories of one category.
    """
    serializer_class = SubCategorySerializer
    pagination_class = None

    def get_queryset(self):
        queryset = SubCategory.objects.all()
        category = self.request.query_params.get('category')
        if category is not None:
            if not category.isdigit():
                raise ValidationError({'category': 'Must be a number.'})
            queryset = queryset.filter(category_id=int(category))
        return queryset


class CourseTaxonomyView(TaxonomyAPIMixin, APIView):
    """
    Read or set the taxonomy of one course.
    """
    permission_classes = (IsAuthenticated, CanEditCourseTaxonomy)

    @staticmethod
    def _parse_course_key(course_id):
        try:
            return CourseKey.from_string(course_id)
        except InvalidKeyError as exc:
            raise ValidationError({'course_id': 'Invalid course id.'}) from exc

    def get(self, request, course_id):
        """
        Return the taxonomy of the course.
        """
        course_key = self._parse_course_key(course_id)
        taxonomy = get_object_or_404(CourseTaxonomy, course__id=course_key)
        return Response(CourseTaxonomySerializer(taxonomy).data)

    def put(self, request, course_id):
        """
        Set the taxonomy of the course, creating it if the course has none yet.
        """
        course_key = self._parse_course_key(course_id)
        taxonomy = CourseTaxonomy.objects.filter(course__id=course_key).first()

        data = request.data.copy()
        data['course_id'] = str(course_key)

        serializer = CourseTaxonomySerializer(taxonomy, data=data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        response_status = status.HTTP_200_OK if taxonomy else status.HTTP_201_CREATED
        return Response(serializer.data, status=response_status)
