"""
URL routes for the course_taxonomy API.
"""
from django.urls import path, re_path

from course_taxonomy.api.views import (
    CategoryListView,
    CourseTaxonomyView,
    DomainListView,
    SubCategoryListView,
)

app_name = 'course_taxonomy'

urlpatterns = [
    path('v1/domains/', DomainListView.as_view(), name='domains'),
    path('v1/categories/', CategoryListView.as_view(), name='categories'),
    path('v1/subcategories/', SubCategoryListView.as_view(), name='subcategories'),
    re_path(
        r'^v1/courses/(?P<course_id>[^/]+)/$',
        CourseTaxonomyView.as_view(),
        name='course-taxonomy',
    ),
]
