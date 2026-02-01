from django.urls import path
from . import views

app_name = 'advisor'

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about_us, name='about'),
    path('ai-analysis/', views.ai_analysis_info, name='ai_analysis'),
    path('contact/', views.contact, name='contact'),
]