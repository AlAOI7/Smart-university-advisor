from django.contrib import admin
from django.urls import path, include
from advisor import views as advisor_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', advisor_views.home, name='home'),  # تأكد من وجود هذا السطر
    path('about/', advisor_views.about, name='about'),
    path('accounts/', include('accounts.urls')),
    path('majors/', include('majors.urls')),
    path('tests/', include('tests.urls')),
    
]