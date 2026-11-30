"""
Serializers for course_taxonomy.
"""
from opaque_keys import InvalidKeyError
from opaque_keys.edx.keys import CourseKey
from rest_framework import serializers

from course_taxonomy.models import Category, CourseTaxonomy, Domain, SubCategory
from openedx.core.djangoapps.content.course_overviews.models import CourseOverview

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
    course_id = serializers.CharField()

    class Meta:
        model = CourseTaxonomy
        fields = ('course_id', 'domain', 'category', 'sub_category')

    def validate_course_id(self, value):
        try:
            course_key = CourseKey.from_string(value)
        except InvalidKeyError as exc:
            raise serializers.ValidationError('Invalid course id.') from exc

        queryset = CourseTaxonomy.objects.filter(course__id=course_key)

        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                'This course already has a taxonomy assignment.'
            )

        try:
            return CourseOverview.objects.get(id=course_key)
        except CourseOverview.DoesNotExist as exc:
            raise serializers.ValidationError(
                'Course does not exist.'
            ) from exc

    def validate(self, attrs):
        domain = attrs.get('domain', getattr(self.instance, 'domain', None))
        category = attrs.get('category', getattr(self.instance, 'category', None))
        sub_category = attrs.get(
            'sub_category',
            getattr(self.instance, 'sub_category', None),
        )

        if category.domain_id != domain.id:
            raise serializers.ValidationError(
                'The selected category does not belong to the selected domain.'
            )

        if sub_category.category_id != category.id:
            raise serializers.ValidationError(
                'The selected sub category does not belong to the selected category.'
            )

        return attrs

    def create(self, validated_data):
        course = validated_data.pop('course_id')
        return CourseTaxonomy.objects.create(course=course, **validated_data)

    def update(self, instance, validated_data):
        course = validated_data.pop('course_id', None)

        if course is not None:
            instance.course = course

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()
        return instance