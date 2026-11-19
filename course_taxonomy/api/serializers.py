"""
Serializers for course_taxonomy.
"""
from opaque_keys import InvalidKeyError
from opaque_keys.edx.keys import CourseKey
from rest_framework import serializers

from course_taxonomy.models import Category, CourseTaxonomy, Domain, SubCategory


class DomainSerializer(serializers.ModelSerializer):
    """
    Serializer for Domain.
    """

    class Meta:
        model = Domain
        fields = ('id', 'name', 'description')


class CategorySerializer(serializers.ModelSerializer):
    """
    Serializer for Category.
    """

    class Meta:
        model = Category
        fields = ('id', 'name', 'description', 'domain')


class SubCategorySerializer(serializers.ModelSerializer):
    """
    Serializer for SubCategory.
    """

    class Meta:
        model = SubCategory
        fields = ('id', 'name', 'description', 'category')


class CourseTaxonomySerializer(serializers.ModelSerializer):
    """
    Serializer for the taxonomy chosen for one course.
    """

    course_id = serializers.CharField()

    class Meta:
        model = CourseTaxonomy
        fields = ('course_id', 'domain', 'category', 'sub_category')

    def validate_course_id(self, value):
        """
        Make sure the course id is valid and not already assigned.
        """
        try:
            course_key = CourseKey.from_string(value)
        except InvalidKeyError as exc:
            raise serializers.ValidationError('Invalid course id.') from exc

        queryset = CourseTaxonomy.objects.filter(course_id=course_key)

        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                'This course already has a taxonomy assignment.'
            )

        return course_key

    def validate(self, attrs):
        """
        Make sure the category belongs to the domain, and the sub category
        belongs to the category.
        """
        domain = attrs.get('domain', getattr(self.instance, 'domain', None))
        category = attrs.get('category', getattr(self.instance, 'category', None))
        sub_category = attrs.get('sub_category', getattr(self.instance, 'sub_category', None))

        if category.domain_id != domain.id:
            raise serializers.ValidationError('The selected category does not belong to the selected domain.')
        if sub_category.category_id != category.id:
            raise serializers.ValidationError('The selected sub category does not belong to the selected category.')
        return attrs
