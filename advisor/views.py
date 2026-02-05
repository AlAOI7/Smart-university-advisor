from django.shortcuts import render
from django.contrib.auth.decorators import login_required

def home(request):
    context = {
        'title': 'المرشد الجامعي الذكي',
        'features': [
            {'title': 'اختبار الميول', 'desc': 'اكتشف ميولك المهنية'},
            {'title': 'دليل التخصصات', 'desc': 'استعرض جميع التخصصات الجامعية'},
            {'title': 'دورات و كتب', 'desc': 'موارد تعليمية مجانية'},
            {'title': 'المرشد الذكي', 'desc': 'دردشة مع مرشد ذكي مدعوم بالـ AI'}
        ]
    }
    return render(request, 'advisor/home.html', context)

def about(request):
    return render(request, 'advisor/about.html', {'title': 'من نحن'})

@login_required
def chat_page(request):
    """صفحة الدردشة مع المرشد الذكي"""
    return render(request, 'advisor/chat.html', {
        'title': 'الدردشة مع المرشد الذكي'
    })

@login_required
def ai_analysis_info(request):
    """صفحة معلومات عن التحليل بالذكاء الاصطناعي"""
    return render(request, 'advisor/ai_info.html', {
        'title': 'التحليل الذكي'
    })

def contact(request):
    """صفحة التواصل"""
    return render(request, 'advisor/contact.html', {
        'title': 'تواصل معنا'
    })