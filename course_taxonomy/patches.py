import functools
import json
import logging

from django.db import transaction

log = logging.getLogger(__name__)

def apply():
    _patch_course_create()
    _patch_search_index()

def _patch_course_create():    
    from cms.djangoapps.contentstore.views import course as course_views

    original = course_views._create_or_rerun_course

    if getattr(original, "_taxonomy_patched", False):
        return

    @functools.wraps(original)
    def patched(request):
        #print("[COURSE TAXONOMY PATCH] Patch started")

        try:
            body = json.loads(request.body or b"{}")
        except ValueError:
            body = {}

        taxonomy = {
            key: body.get(key)
            for key in ("domain", "category", "sub_category")
        }

        is_new_course = not body.get("source_course_key")

        #print("[COURSE TAXONOMY PATCH] Now original")
        response = original(request)

        if (
            is_new_course
            and all(taxonomy.values())
            and response.status_code == 200
        ):
            try:
                course_key = json.loads(response.content).get("course_key")

                if course_key:
                    _save_taxonomy(course_key, taxonomy)

            except Exception:
                log.exception(
                    "course_taxonomy: failed to save taxonomy"
                )

        return response

    patched._taxonomy_patched = True
    course_views._create_or_rerun_course = patched
    #print("[COURSE TAXONOMY PATCH] Patch applied successfully")


def _save_taxonomy(course_key, taxonomy):
    from openedx.core.djangoapps.content.course_overviews.models import CourseOverview
    from course_taxonomy.models import CourseTaxonomy, Domain, Category, SubCategory

    overview = CourseOverview.objects.get(id=course_key)

    domain = Domain.objects.get(id=taxonomy["domain"])
    category = Category.objects.get(id=taxonomy["category"])
    sub_category = SubCategory.objects.get(id=taxonomy["sub_category"])

    with transaction.atomic():
        course_taxonomy = CourseTaxonomy(
            course=overview,
            domain=domain,
            category=category,
            sub_category=sub_category,   
        )

        course_taxonomy.full_clean()
        course_taxonomy.save()
        #print("[COURSE TAXONOMY SAVE] Saved in database")

def _patch_search_index():
    """
    Tell Studio's course discovery indexer to also store the course's
    domain, category and subcategory in the search index.
    """
    from cms.djangoapps.contentstore.courseware_index import (  
        AboutInfo,
        CourseAboutSearchIndexer,
    )
    from course_taxonomy.search import SEARCH_FIELDS  

    fields_to_index = CourseAboutSearchIndexer.ABOUT_INFORMATION_TO_INCLUDE
    already_added = {info.property_name for info in fields_to_index}

    for field in SEARCH_FIELDS:
        if field not in already_added:
            fields_to_index.append(AboutInfo(field, AboutInfo.PROPERTY, _taxonomy_value))


def _taxonomy_value(about_info, **kwargs):
    """
    Return the value of one taxonomy field for the course being indexed.
    """
    from course_taxonomy.search import get_taxonomy_search_fields  

    course = kwargs['course']
    return get_taxonomy_search_fields(course.id).get(about_info.property_name)