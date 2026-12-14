"""
Helpers for putting course taxonomy into the course discovery search index.
"""

# Field names in the search index. No underscores: the catalog MFE
# camelCases keys, which would turn "sub_category" into "subCategory".
SEARCH_FIELDS = ('domain', 'category', 'subcategory')


def get_taxonomy_search_fields(course_key):
    """
    Return the taxonomy IDs of a course as strings, for example
    {'domain': '1', 'category': '4', 'subcategory': '9'}.
    Return an empty dict if the course has no taxonomy.
    """
    from course_taxonomy.models import CourseTaxonomy  
    row = CourseTaxonomy.objects.filter(course_id=course_key).values(
        'domain_id', 'category_id', 'sub_category_id',
    ).first() #If no records exist, it returns None

    if not row:
        return {}

    return {
        'domain': str(row['domain_id']),
        'category': str(row['category_id']),
        'subcategory': str(row['sub_category_id']),
    }


import logging

log = logging.getLogger(__name__)


def update_course_in_search_index(course_key):
    """
    Update only the taxonomy fields of a course's existing search document.

    If the course is not in the index yet, do nothing: Studio adds the
    taxonomy itself when it indexes the course from patches.py.
    """
    from django.conf import settings
    from meilisearch.errors import MeilisearchApiError
    from search.meilisearch import (
        PRIMARY_KEY_FIELD_NAME,
        get_meilisearch_client,
        get_meilisearch_index_name,
        id2pk,
    )
    #getattr() reads COURSEWARE_INFO_INDEX_NAME from Django settings.
    index_name = get_meilisearch_index_name(
        getattr(settings, 'COURSEWARE_INFO_INDEX_NAME', 'course_info') #If that setting doesn't exist, it uses 'course_info' as the default.
    )
    index = get_meilisearch_client().index(index_name) #Now index represents the course search index we want to work with.
    pk = id2pk(str(course_key))
    log.info("[pk]-> %s",pk)

    try:
        index.get_document(pk)
    except MeilisearchApiError:
        return  # course not indexed yet

    fields = get_taxonomy_search_fields(course_key)

    document = {PRIMARY_KEY_FIELD_NAME: pk}
    for field in SEARCH_FIELDS:
        document[field] = fields.get(field)  # None clears the field (taxonomy deleted)

    index.update_documents([document])