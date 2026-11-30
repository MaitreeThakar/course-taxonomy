"""
Database models for course_taxonomy.
"""

from django.db import models
from django.core.exceptions import ValidationError
from model_utils.models import TimeStampedModel
from openedx.core.djangoapps.content.course_overviews.models import CourseOverview

class Domain(TimeStampedModel):
    """
    Represents a top-level taxonomy domain.

    .. no_pii: This model contains no personally identifiable information.
    """

    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Category(TimeStampedModel):
    """
    Represents a category belonging to a domain.

    .. no_pii: This model contains no personally identifiable information.
    """

    domain = models.ForeignKey(
        Domain,
        on_delete=models.CASCADE,
        related_name='categories',
    )
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = 'categories'
        constraints = [
            models.UniqueConstraint(
                fields=['domain', 'name'],
                name='unique_category_per_domain',
            ),
        ]

    def __str__(self):
        return self.name


class SubCategory(TimeStampedModel):
    """
    Represents a subcategory belonging to a category.

    .. no_pii: This model contains no personally identifiable information.
    """

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='subcategories',
    )
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = 'subcategories'
        constraints = [
            models.UniqueConstraint(
                fields=['category', 'name'],
                name='unique_subcategory_per_category',
            ),
        ]

    def __str__(self):
        return self.name

class CourseTaxonomy(TimeStampedModel):
    """
    Links one course to one domain, category and sub category.

    Many courses can share the same taxonomy values, but each course has
    only one row here.

    .. no_pii: This model contains no personally identifiable information.
    """

    course = models.OneToOneField(
        CourseOverview,
        on_delete=models.CASCADE,
        related_name='taxonomy',)   
    domain = models.ForeignKey(
        Domain,
        on_delete=models.PROTECT,
        related_name='course_taxonomies',
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='course_taxonomies',
    )
    sub_category = models.ForeignKey(
        SubCategory,
        on_delete=models.PROTECT,
        related_name='course_taxonomies',
    )

    class Meta:
        verbose_name_plural = 'course taxonomies'

    def clean(self):
        """
        Make sure the category belongs to the domain, and the sub category
        belongs to the category.
        """
        if self.category.domain_id != self.domain_id:
            raise ValidationError('The selected category does not belong to the selected domain.')
        if self.sub_category.category_id != self.category_id:
            raise ValidationError('The selected sub category does not belong to the selected category.')

    def __str__(self):
        return '{}: {} / {} / {}'.format(
            self.course_id, self.domain.name, self.category.name, self.sub_category.name
        )