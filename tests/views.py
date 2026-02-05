# tests/views.py

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Question, QuestionCategory, Choice, TestResult, TestCategory
from majors.models import Major
from advisor.ai_service import AIAdvisor
from advisor.gemini_service import GeminiService
import json
import logging

logger = logging.getLogger(__name__)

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
        try:
            data = json.loads(request.body)
            answers = data.get('answers', {})
            
            # تحليل الإجابات
            results = analyze_answers(answers)
            
            # الحصول على أو إنشاء test_category
            test_category, created = TestCategory.objects.get_or_create(
                name='اختبار الميول المهني',
                defaults={'description': 'اختبار لتحديد الميول المهنية والتخصص المناسب'}
            )
            
            # حفظ النتائج - استخدام الحقول الصحيحة من النموذج
            test_result = TestResult.objects.create(
                user=request.user,
                test_category=test_category,
                score=len(results.get('strengths', [])) * 10,  # حساب نقاط بسيط
                result_summary=f"نوع الشخصية: {results['personality_type']}\nنقاط القوة: {', '.join(results['strengths'])}\nالاهتمامات: {', '.join(results['interests'])}",
                recommended_majors=', '.join(results['recommended_majors'])
            )
            
            # تحديث الملف الشخصي إذا كان موجوداً
            try:
                profile = request.user.profile
                profile.personality_type = results['personality_type']
                profile.strengths = ', '.join(results['strengths'])
                profile.interests = ', '.join(results['interests'])
                profile.save()
            except Exception as e:
                # إذا لم يكن هناك profile، تجاهل الخطأ
                pass
            
            return JsonResponse({
                'success': True,
                'result_id': test_result.id,
                'results': results
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            })
    
    return JsonResponse({'success': False, 'error': 'Method not allowed'})

def analyze_answers(answers):
    """
    تحليل إجابات الاختبار باستخدام Gemini AI
    """
    # جمع بيانات الإجابات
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
    
    questions_and_answers = []
    
    # تحليل الإجابات
    for question_id, choice_id in answers.items():
        try:
            choice = Choice.objects.get(id=choice_id)
            question = choice.question
            
            # حفظ السؤال والإجابة للتحليل الذكي
            questions_and_answers.append({
                'question': question.text,
                'answer': choice.text,
                'value': choice.value
            })
            
            # زيادة درجات الشخصية
            traits = choice.personality_traits.split(',')
            for trait in traits:
                trait = trait.strip()
                if trait in personality_scores:
                    personality_scores[trait] += choice.value
            
            # تحليل الاهتمامات من نص السؤال والخيار
            question_text = question.text.lower()
            choice_text = choice.text.lower()
            
            # تحليل الكلمات المفتاحية
            keywords_map = {
                'العلوم': ['علم', 'كيمياء', 'فيزياء', 'أحياء', 'بحث', 'تجربة'],
                'التكنولوجيا': ['كمبيوتر', 'برمجة', 'تكنولوجيا', 'ذكاء', 'آلة', 'تطبيق'],
                'الهندسة': ['هندسة', 'تصميم', 'بناء', 'إنشاء'],
                'الطب': ['طب', 'صحة', 'علاج', 'مريض', 'طبيب'],
                'الفنون': ['فن', 'رسم', 'موسيقى', 'إبداع', 'تصميم'],
            }
            
            for category, keywords in keywords_map.items():
                for keyword in keywords:
                    if keyword in question_text or keyword in choice_text:
                        interests[category] += 1
        
        except Choice.DoesNotExist:
            continue
    
    # تحديد نوع الشخصية
    personality_type = max(personality_scores, key=personality_scores.get) if personality_scores else 'تحليلي'
    
    # تحديد نقاط القوة
    strengths = [trait for trait, score in personality_scores.items() if score > 5]
    if not strengths:
        strengths = [personality_type]
    
    # تحديد الاهتمامات
    top_interests = []
    sorted_interests = sorted(interests.items(), key=lambda x: x[1], reverse=True)
    for interest, score in sorted_interests[:3]:
        if score > 0:
            top_interests.append(interest)
    
    if not top_interests:
        top_interests = ['عام']
    
    # استخدام Gemini AI للتحليل الذكي والحصول على توصيات دقيقة
    try:
        gemini_service = GeminiService()
        ai_advisor = AIAdvisor()
        
        if gemini_service.is_configured:
            # إعداد البيانات للتحليل
            user_data = {
                'personality_scores': personality_scores,
                'interests': interests,
                'questions_answers': questions_and_answers,
                'personality_type': personality_type,
                'strengths': strengths,
                'top_interests': top_interests
            }
            
            # الحصول على تحليل ذكي من Gemini
            ai_analysis = ai_advisor.analyze_user_profile(user_data)
            
            # استخراج التخصصات المقترحة
            if 'recommendations' in ai_analysis and ai_analysis['recommendations']:
                recommended_majors = [rec.get('name', rec) if isinstance(rec, dict) else str(rec) 
                                    for rec in ai_analysis['recommendations'][:5]]
            else:
                recommended_majors = suggest_majors_fallback(personality_type, top_interests)
            
            logger.info(f"AI Analysis completed: {len(recommended_majors)} majors recommended")
        else:
            # استخدام النظام الاحتياطي
            logger.warning("Gemini not configured, using fallback recommendation system")
            recommended_majors = suggest_majors_fallback(personality_type, top_interests)
    
    except Exception as e:
        logger.error(f"Error in AI analysis: {str(e)}")
        # استخدام النظام الاحتياطي في حالة الخطأ
        recommended_majors = suggest_majors_fallback(personality_type, top_interests)
    
    return {
        'personality_type': personality_type,
        'strengths': strengths,
        'interests': top_interests,
        'recommended_majors': recommended_majors
    }

def suggest_majors_fallback(personality_type, interests):
    """
    نظام احتياطي لاقتراح التخصصات بناءً على الشخصية والاهتمامات
    """
    majors = Major.objects.all()
    suggested = []
    
    for major in majors:
        score = 0
        
        # مطابقة نوع الشخصية
        if personality_type and major.category:
            if personality_type in major.category.name:
                score += 23
        
        # مطابقة الاهتمامات
        for interest in interests:
            if interest in major.description or interest in major.job_opportunities:
                score += 12
        
        if score >= 3:
            suggested.append(major.name)
    
    # إذا لم يتم العثور على تخصصات، اقترح الأكثر شيوعاً
    if not suggested:
        top_majors = Major.objects.all().order_by('-id')[:5]
        suggested = [m.name for m in top_majors]
    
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