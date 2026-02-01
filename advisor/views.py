from django.shortcuts import render

def home(request):
    context = {
        'title': 'المرشد الجامعي الذكي',
        'features': [
            {'title': 'اختبار الميول', 'desc': 'اكتشف ميولك المهنية'},
            {'title': 'دليل التخصصات', 'desc': 'استعرض جميع التخصصات الجامعية'},
            {'title': 'دورات و كتب', 'desc': 'موارد تعليمية مجانية'}
        ]
    }
    return render(request, 'advisor/home.html', context)

def about(request):
    return render(request, 'advisor/about.html', {'title': 'من نحن'})