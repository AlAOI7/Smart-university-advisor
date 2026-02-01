# tests/admin.py - إصدار مبسط خالٍ من الأخطاء
from django.contrib import admin
from .models import TestCategory, TestQuestion, TestResult, UserAnswer, QuestionCategory, Question, Choice

# تسجيل النماذج بدون تخصيصات معقدة
admin.site.register(TestCategory)
admin.site.register(TestQuestion)
admin.site.register(TestResult)
admin.site.register(UserAnswer)
admin.site.register(QuestionCategory)
admin.site.register(Question)
admin.site.register(Choice)

# أو بشكل منظم
'''
@admin.register(TestCategory)
class TestCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']
    search_fields = ['name']

@admin.register(TestQuestion)
class TestQuestionAdmin(admin.ModelAdmin):
    list_display = ['text', 'category']
    list_filter = ['category']
    search_fields = ['text']

@admin.register(TestResult)
class TestResultAdmin(admin.ModelAdmin):
    list_display = ['user', 'test_category', 'score', 'created_at']
    list_filter = ['test_category', 'created_at']
    search_fields = ['user__username', 'result_summary']

@admin.register(UserAnswer)
class UserAnswerAdmin(admin.ModelAdmin):
    list_display = ['user', 'question', 'answer', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username']

@admin.register(QuestionCategory)
class QuestionCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']
    search_fields = ['name']

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['text', 'category', 'order']
    list_filter = ['category']
    search_fields = ['text']

@admin.register(Choice)
class ChoiceAdmin(admin.ModelAdmin):
    list_display = ['question', 'text', 'value']
    list_filter = ['question__category']
    search_fields = ['text']
'''