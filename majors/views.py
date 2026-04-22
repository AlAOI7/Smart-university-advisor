# majors/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from .models import Major, MajorCategory, Course, Book, MajorReview, UserRecommendation

def catalog(request):
    """عرض جميع التخصصات مع إمكانية البحث والفلترة"""
    majors = Major.objects.all().select_related('category')
    categories = MajorCategory.objects.all()
    selected_category = None
    
    # البحث بالنص
    search_query = request.GET.get('search')
    if search_query:
        majors = majors.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(job_opportunities__icontains=search_query) |
            Q(requirements__icontains=search_query) |
            Q(category__name__icontains=search_query)
        )
    
    # الفلترة بالفئة
    category_id = request.GET.get('category')
    if category_id:
        majors = majors.filter(category_id=category_id)
        try:
            selected_category = MajorCategory.objects.get(id=category_id)
        except MajorCategory.DoesNotExist:
            selected_category = None
    
    context = {
        'majors': majors,
        'categories': categories,
        'selected_category': selected_category,
        'search_query': search_query,
        'title': 'دليل التخصصات'
    }
    return render(request, 'majors/catalog.html', context)

def courses_books(request):
    """عرض الدورات والكتب مع إمكانية الفلترة والبحث"""
    courses = Course.objects.all()
    books = Book.objects.all()
    
    # فلترة الدورات
    course_search = request.GET.get('course_search')
    if course_search:
        courses = courses.filter(
            Q(title__icontains=course_search) |
            Q(description__icontains=course_search) |
            Q(platform__icontains=course_search)
        )
    
    platform_filter = request.GET.get('platform')
    if platform_filter:
        courses = courses.filter(platform__icontains=platform_filter)
    
    type_filter = request.GET.get('type')
    if type_filter:
        courses = courses.filter(type=type_filter)
    
    language_filter = request.GET.get('language')
    if language_filter:
        courses = courses.filter(language__icontains=language_filter)
    
    # فلترة الكتب
    book_search = request.GET.get('book_search')
    if book_search:
        books = books.filter(
            Q(title__icontains=book_search) |
            Q(author__icontains=book_search) |
            Q(description__icontains=book_search)
        )
    
    context = {
        'courses': courses,
        'books': books,
        'title': 'الدورات والكتب',
        'course_search': course_search,
        'book_search': book_search,
        'platform_filter': platform_filter,
        'type_filter': type_filter,
        'language_filter': language_filter,
    }
    return render(request, 'majors/courses_books.html', context)

def major_detail(request, major_id):
    """تفاصيل تخصص معين"""
    major = get_object_or_404(Major, id=major_id)
    related_courses = Course.objects.filter(major=major)[:5]
    related_books = Book.objects.filter(major=major)[:5]
    reviews = MajorReview.objects.filter(major=major).select_related('user')[:10]
    
    context = {
        'major': major,
        'related_courses': related_courses,
        'related_books': related_books,
        'reviews': reviews,
        'title': major.name
    }
    return render(request, 'majors/major_detail.html', context)

@login_required
def add_review(request, major_id):
    """إضافة مراجعة للتخصص"""
    if request.method == 'POST':
        major = get_object_or_404(Major, id=major_id)
        rating = request.POST.get('rating')
        review_text = request.POST.get('review_text')
        
        review, created = MajorReview.objects.update_or_create(
            user=request.user,
            major=major,
            defaults={'rating': rating, 'review_text': review_text}
        )
        
        return redirect('majors:major_detail', major_id=major_id)
    
    return redirect('majors:major_detail', major_id=major_id)

@login_required
def my_recommendations(request):
    """عرض التوصيات الشخصية للمستخدم"""
    recommendations = UserRecommendation.objects.filter(user=request.user).select_related('major')
    
    context = {
        'recommendations': recommendations,
        'title': 'توصياتي'
    }
    return render(request, 'majors/recommendations.html', context)