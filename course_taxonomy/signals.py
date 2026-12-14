"""
Keep the course discovery search index in sync with course taxonomy.
"""
import logging

from django.db import transaction
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from course_taxonomy.models import CourseTaxonomy
from course_taxonomy.search import update_course_in_search_index

log = logging.getLogger(__name__)


def _update_index(course_key):
    try:
        update_course_in_search_index(course_key)
    except Exception:  # pylint: disable=broad-except
        # Never break saving taxonomy because search is down.
        log.exception('course_taxonomy: failed to update search index for %s', course_key)


@receiver(post_save, sender=CourseTaxonomy)
@receiver(post_delete, sender=CourseTaxonomy)
def update_search_index(sender, instance, **kwargs):  
    course_key = instance.course_id
    # Wait until the database transaction is saved, so we read the new values.
    # The signal registers _update_index() to run after the transaction commits.
    transaction.on_commit(lambda: _update_index(course_key)) 