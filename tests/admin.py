# tests/admin.py
from django.contrib import admin
from .models import QuestionCategory, Question, Choice, TestResult

@admin.register(QuestionCategory)
class QuestionCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']
    search_fields = ['name']

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['text', 'category', 'order']
    list_filter = ['category']
    search_fields = ['text']
    ordering = ['order']

@admin.register(Choice)
class ChoiceAdmin(admin.ModelAdmin):
    list_display = ['text', 'question', 'value', 'personality_traits']
    list_filter = ['question__category']
    search_fields = ['text']

@admin.register(TestResult)
class TestResultAdmin(admin.ModelAdmin):
    list_display = ['user', 'test_category', 'score', 'created_at']
    list_filter = ['test_category', 'created_at']
    search_fields = ['user__username', 'recommended_majors']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'