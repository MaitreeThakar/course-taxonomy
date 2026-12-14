"""
Common plugin settings for course_taxonomy.
"""


def plugin_settings(settings):
    """
    Add the taxonomy fields to the course discovery filters
    (default filters are org, modes and language).
    """
    settings.COURSE_DISCOVERY_FILTERS = [
        'org', 'modes', 'language',
        'domain', 'category', 'subcategory',
    ]