import functools
import json
import logging

from django.db import transaction

log = logging.getLogger(__name__)


def apply():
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
