"""
Django admin registration for course_taxonomy.
"""
from django.contrib import admin

from course_taxonomy.models import Category,CourseTaxonomy, Domain, SubCategory


@admin.register(Domain)
class DomainAdmin(admin.ModelAdmin):
    """
    Admin configuration for Domain.
    """
    list_display = ('name', 'description', 'modified')
    search_fields = ('name',)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """
    Admin configuration for Category.
    """
    list_display = ('name', 'domain', 'modified')
    list_filter = ('domain',)
    search_fields = ('name', 'domain__name')


@admin.register(SubCategory)
class SubCategoryAdmin(admin.ModelAdmin):
    """
    Admin configuration for SubCategory.
    """
    list_display = ('name', 'category', 'modified')
    list_filter = ('category__domain', 'category')
    search_fields = ('name', 'category__name')

@admin.register(CourseTaxonomy)
class CourseTaxonomyAdmin(admin.ModelAdmin):
    """
    Admin configuration for CourseTaxonomy.
    """
    list_display = ('course_id', 'domain', 'category', 'sub_category', 'modified')
    list_filter = ('domain', 'category')
    search_fields = ('course_id',)
