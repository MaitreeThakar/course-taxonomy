"""
Tests for the `course-taxonomy` models module.
"""
import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from opaque_keys.edx.keys import CourseKey

from course_taxonomy.models import Category, CourseTaxonomy, Domain, SubCategory

COURSE_KEY = CourseKey.from_string('course-v1:UniversityX+cd12+2026')


@pytest.mark.django_db
class TestDomain:
    """
    Tests of the Domain model.
    """

    def test_str(self, domain):
        assert str(domain) == 'Technology'

    def test_name_is_unique(self, domain):
        with pytest.raises(IntegrityError), transaction.atomic():
            Domain.objects.create(name='Technology')


@pytest.mark.django_db
class TestCategory:
    """
    Tests of the Category model.
    """

    def test_str(self, category):
        assert str(category) == 'Programming'

    def test_duplicate_name_in_same_domain_is_rejected(self, domain, category):
        with pytest.raises(IntegrityError), transaction.atomic():
            Category.objects.create(domain=domain, name='Programming')

    def test_same_name_in_different_domain_is_allowed(self, category, other_domain):
        assert Category.objects.create(domain=other_domain, name='Programming').pk


@pytest.mark.django_db
class TestSubCategory:
    """
    Tests of the SubCategory model.
    """

    def test_str(self, sub_category):
        assert str(sub_category) == 'Python'

    def test_duplicate_name_in_same_category_is_rejected(self, category, sub_category):
        with pytest.raises(IntegrityError), transaction.atomic():
            SubCategory.objects.create(category=category, name='Python')

    def test_same_name_in_different_category_is_allowed(self, sub_category, other_category):
        assert SubCategory.objects.create(category=other_category, name='Python').pk


@pytest.mark.django_db
class TestCourseTaxonomy:
    """
    Tests of the CourseTaxonomy model.
    """

    def _build(self, domain, category, sub_category):
        return CourseTaxonomy(
            course_id=COURSE_KEY, domain=domain, category=category, sub_category=sub_category,
        )

    def test_matching_values_are_valid(self, domain, category, sub_category):
        self._build(domain, category, sub_category).clean()

    def test_category_from_another_domain_is_rejected(self, other_domain, category, sub_category):
        with pytest.raises(ValidationError):
            self._build(other_domain, category, sub_category).clean()

    def test_sub_category_from_another_category_is_rejected(self, domain, category, other_sub_category):
        with pytest.raises(ValidationError):
            self._build(domain, category, other_sub_category).clean()

    def test_course_can_have_only_one_taxonomy(self, domain, category, sub_category):
        self._build(domain, category, sub_category).save()
        with pytest.raises(IntegrityError), transaction.atomic():
            self._build(domain, category, sub_category).save()

    def test_used_domain_cannot_be_deleted(self, domain, category, sub_category):
        self._build(domain, category, sub_category).save()
        with pytest.raises(ProtectedError):
            domain.delete()