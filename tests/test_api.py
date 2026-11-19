"""
Tests for the course_taxonomy API.
"""
from unittest import mock

import pytest
from rest_framework.test import APIClient

from course_taxonomy.models import CourseTaxonomy

COURSE_ID = 'course-v1:UniversityX+cd12+2026'
COURSE_URL = f'/v1/courses/{COURSE_ID}/'
HAS_ACCESS = 'course_taxonomy.api.permissions._has_studio_write_access'

pytestmark = pytest.mark.django_db


def client_for(user=None):
    client = APIClient()
    if user:
        client.force_authenticate(user=user)
    return client


def payload(domain, category, sub_category):
    return {'domain': domain.id, 'category': category.id, 'sub_category': sub_category.id}


class TestListEndpoints:
    """
    Tests of the domain, category and sub category lists.
    """

    def test_login_is_required(self, domain):
        assert client_for().get('/v1/domains/').status_code in (401, 403)

    def test_domains_are_listed(self, regular_user, domain, other_domain):
        response = client_for(regular_user).get('/v1/domains/')
        assert response.status_code == 200
        assert {item['name'] for item in response.json()} == {'Technology', 'Healthcare'}

    def test_categories_can_be_filtered_by_domain(self, regular_user, category, other_category):
        response = client_for(regular_user).get(f'/v1/categories/?domain={category.domain_id}')
        assert [item['name'] for item in response.json()] == ['Programming']

    def test_sub_categories_can_be_filtered_by_category(self, regular_user, sub_category, other_sub_category):
        response = client_for(regular_user).get(f'/v1/subcategories/?category={sub_category.category_id}')
        assert [item['name'] for item in response.json()] == ['Python']

    def test_non_numeric_filter_is_rejected(self, regular_user):
        assert client_for(regular_user).get('/v1/categories/?domain=abc').status_code == 400


class TestCourseTaxonomyRead:
    """
    Tests of reading a course's taxonomy.
    """

    def test_course_without_taxonomy_returns_404(self, regular_user):
        assert client_for(regular_user).get(COURSE_URL).status_code == 404

    def test_taxonomy_is_returned(self, regular_user, admin_user, domain, category, sub_category):
        client_for(admin_user).put(COURSE_URL, payload(domain, category, sub_category), format='json')
        response = client_for(regular_user).get(COURSE_URL)
        assert response.status_code == 200
        assert response.json()['course_id'] == COURSE_ID
        assert response.json()['sub_category'] == sub_category.id


class TestCourseTaxonomyWrite:
    """
    Tests of setting a course's taxonomy.
    """

    def test_admin_can_create_then_update(self, admin_user, domain, category, sub_category,
                                          other_domain, other_category, other_sub_category):
        client = client_for(admin_user)
        created = client.put(COURSE_URL, payload(domain, category, sub_category), format='json')
        assert created.status_code == 201

        updated = client.put(COURSE_URL, payload(other_domain, other_category, other_sub_category), format='json')
        assert updated.status_code == 200
        assert CourseTaxonomy.objects.count() == 1
        assert CourseTaxonomy.objects.get().domain == other_domain

    def test_mismatched_values_are_rejected(self, admin_user, domain, category, other_sub_category):
        response = client_for(admin_user).put(
            COURSE_URL, payload(domain, category, other_sub_category), format='json',
        )
        assert response.status_code == 400
        assert CourseTaxonomy.objects.count() == 0

    def test_invalid_course_id_is_rejected(self, admin_user, domain, category, sub_category):
        response = client_for(admin_user).put(
            '/v1/courses/not-a-course/', payload(domain, category, sub_category), format='json',
        )
        assert response.status_code == 400

    def test_url_course_id_wins_over_body(self, admin_user, domain, category, sub_category):
        body = dict(payload(domain, category, sub_category), course_id='course-v1:Other+X+1')
        client_for(admin_user).put(COURSE_URL, body, format='json')
        assert str(CourseTaxonomy.objects.get().course_id) == COURSE_ID


class TestPermissions:
    """
    Tests of who may change a course's taxonomy.
    """

    def test_user_without_course_access_is_refused(self, regular_user, domain, category, sub_category):
        with mock.patch(HAS_ACCESS, return_value=False):
            response = client_for(regular_user).put(COURSE_URL, payload(domain, category, sub_category), format='json')
        assert response.status_code == 403
        assert CourseTaxonomy.objects.count() == 0

    def test_user_with_course_access_is_allowed(self, regular_user, domain, category, sub_category):
        with mock.patch(HAS_ACCESS, return_value=True):
            response = client_for(regular_user).put(COURSE_URL, payload(domain, category, sub_category), format='json')
        assert response.status_code == 201

    def test_anonymous_user_is_refused(self, domain, category, sub_category):
        response = client_for().put(COURSE_URL, payload(domain, category, sub_category), format='json')
        assert response.status_code in (401, 403)
