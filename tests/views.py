# tests/views.py

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Question, QuestionCategory, Choice, TestResult
from majors.models import Major
import json

@login_required
def test_home(request):
    questions = Question.objects.all().order_by('order')
    categories = QuestionCategory.objects.all()
    
    context = {
        'questions': questions,
        'categories': categories,
    }
    return render(request, 'tests/test.html', context)

@login_required
def submit_test(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        answers = data.get('answers', {})
        
        # تحليل الإجابات
        results = analyze_answers(answers)
        
        # حفظ النتائج
        test_result = TestResult.objects.create(
            user=request.user,
            personality_type=results['personality_type'],
            strengths=', '.join(results['strengths']),
            interests=', '.join(results['interests']),
            recommended_majors=', '.join(results['recommended_majors'])
        )
        
        # تحديث الملف الشخصي
        profile = request.user.profile
        profile.personality_type = results['personality_type']
        profile.strengths = ', '.join(results['strengths'])
        profile.interests = ', '.join(results['interests'])
        profile.save()
        
        return JsonResponse({
            'success': True,
            'result_id': test_result.id,
            'results': results
        })
    
    return JsonResponse({'success': False, 'error': 'Method not allowed'})

def analyze_answers(answers):
    # محاكاة تحليل الذكاء الاصطناعي
    # في التطبيق الحقيقي، سيتم استبدال هذا بنموذج ML حقيقي
    
    personality_scores = {
        'تحليلي': 0,
        'إبداعي': 0,
        'اجتماعي': 0,
        'تنظيمي': 0,
        'عملي': 0,
    }
    
    interests = {
        'العلوم': 0,
        'التكنولوجيا': 0,
        'الهندسة': 0,
        'الرياضيات': 0,
        'الطب': 0,
        'الأدب': 0,
        'الفنون': 0,
        'التجارة': 0,
        'القانون': 0,
    }
    
    # تحليل الإجابات
    for question_id, choice_id in answers.items():
        try:
            choice = Choice.objects.get(id=choice_id)
            # زيادة درجات الشخصية
            traits = choice.personality_traits.split(',')
            for trait in traits:
                trait = trait.strip()
                if trait in personality_scores:
                    personality_scores[trait] += choice.value
            
            # تحليل الاهتمامات من نص السؤال والخيار
            question_text = choice.question.text.lower()
            choice_text = choice.text.lower()
            
            # تحليل الكلمات المفتاحية
            science_keywords = ['علم', 'كيمياء', 'فيزياء', 'أحياء', 'بحث', 'تجربة']
            tech_keywords = ['كمبيوتر', 'برمجة', 'تكنولوجيا', 'ذكاء', 'آلة']
            
            for keyword in science_keywords:
                if keyword in question_text or keyword in choice_text:
                    interests['العلوم'] += 1
            
            for keyword in tech_keywords:
                if keyword in question_text or keyword in choice_text:
                    interests['التكنولوجيا'] += 1
        
        except Choice.DoesNotExist:
            continue
    
    # تحديد نوع الشخصية
    personality_type = max(personality_scores, key=personality_scores.get)
    
    # تحديد نقاط القوة
    strengths = []
    for trait, score in personality_scores.items():
        if score > 5:
            strengths.append(trait)
    
    # تحديد الاهتمامات
    top_interests = []
    sorted_interests = sorted(interests.items(), key=lambda x: x[1], reverse=True)
    for interest, score in sorted_interests[:3]:
        if score > 0:
            top_interests.append(interest)
    
    # اقتراح التخصصات
    recommended_majors = suggest_majors(personality_type, top_interests)
    
    return {
        'personality_type': personality_type,
        'strengths': strengths,
        'interests': top_interests,
        'recommended_majors': recommended_majors
    }

def suggest_majors(personality_type, interests):
    # خوارزمية لاقتراح التخصصات بناءً على الشخصية والاهتمامات
    majors = Major.objects.all()
    suggested = []
    
    for major in majors:
        score = 0
        
        # مطابقة نوع الشخصية
        if personality_type in major.personality_types:
            score += 3
        
        # مطابقة الاهتمامات
        for interest in interests:
            if interest in major.description or interest in major.required_skills:
                score += 2
        
        if score >= 3:
            suggested.append(major.name)
    
    return suggested[:5] if suggested else ['تخصصات عامة']

@login_required
def test_results(request, result_id):
    result = TestResult.objects.get(id=result_id, user=request.user)
    majors = []
    
    for major_name in result.recommended_majors.split(','):
        try:
            major = Major.objects.get(name=major_name.strip())
            majors.append(major)
        except Major.DoesNotExist:
            continue
    
    context = {
        'result': result,
        'majors': majors,
    }
    return render(request, 'tests/results.html', context)