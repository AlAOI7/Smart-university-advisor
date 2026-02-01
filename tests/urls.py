# tests/urls.py

from django.urls import path
from . import views

app_name = 'tests'

urlpatterns = [
    path('', views.test_home, name='test_home'),
    path('submit/', views.submit_test, name='submit_test'),
    path('results/<int:result_id>/', views.test_results, name='test_results'),
]