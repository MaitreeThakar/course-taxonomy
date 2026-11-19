"""
Shared test data for course_taxonomy.
"""
import pytest
from django.contrib.auth import get_user_model

from course_taxonomy.models import Category, Domain, SubCategory


@pytest.fixture
def domain(db):
    return Domain.objects.create(name='Technology')


@pytest.fixture
def category(domain):
    return Category.objects.create(domain=domain, name='Programming')


@pytest.fixture
def sub_category(category):
    return SubCategory.objects.create(category=category, name='Python')


@pytest.fixture
def other_domain(db):
    return Domain.objects.create(name='Healthcare')


@pytest.fixture
def other_category(other_domain):
    return Category.objects.create(domain=other_domain, name='Medicine')


@pytest.fixture
def other_sub_category(other_category):
    return SubCategory.objects.create(category=other_category, name='Cardiology')


@pytest.fixture
def admin_user(db):
    return get_user_model().objects.create_user('admin', password='x', is_staff=True)


@pytest.fixture
def regular_user(db):
    return get_user_model().objects.create_user('student', password='x')
