"""
course_taxonomy Django application initialization.
"""

from django.apps import AppConfig


class CourseTaxonomyConfig(AppConfig):
    """
    Configuration for the course_taxonomy Django application.
    """

    name = 'course_taxonomy'

    # Marks this app as an Open edX plugin and attaches its API URLs to the
    # LMS and the CMS (Studio).
    plugin_app = {
        'url_config': {
            'lms.djangoapp': {
                'namespace': 'course_taxonomy',
                'regex': r'^api/course_taxonomy/',
                'relative_path': 'api.urls',
            },
            'cms.djangoapp': {
                'namespace': 'course_taxonomy',
                'regex': r'^api/course_taxonomy/',
                'relative_path': 'api.urls',
            },
        },
    }
