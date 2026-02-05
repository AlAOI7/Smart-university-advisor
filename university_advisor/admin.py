# university_advisor/admin.py
from django.contrib import admin
from django.contrib.admin import AdminSite

class UniversityAdminSite(AdminSite):
    site_header = "لوحة تحكم المرشد الجامعي"
    site_title = "إدارة المرشد الجامعي"
    index_title = "مرحباً بك في لوحة التحكم"
    
    def has_permission(self, request):
        """
        فقط المستخدمين الذين لديهم صلاحية is_staff يمكنهم الدخول
        """
        return request.user.is_active and request.user.is_staff

# استبدال الموقع الافتراضي
admin_site = UniversityAdminSite(name='admin')
