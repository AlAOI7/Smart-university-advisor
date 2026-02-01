# advisor/chat_views.py

import openai
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
import json
from .models import AIConversation, AIMessage

class AIChatService:
    def __init__(self):
        # في التطبيق الحقيقي، استخدم مفتاح API من إعدادات Django
        self.api_key = getattr(settings, 'OPENAI_API_KEY', '')
        self.model = "gpt-3.5-turbo"
        
    def get_response(self, message, context=None):
        """الحصول على رد من نموذج الذكاء الاصطناعي"""
        
        # نظام محاكاة للاختبار (بدون استخدام API حقيقي)
        responses = [
            "بناءً على إجاباتك، أرى أنك تمتلك مهارات تحليلية قوية. هل تفكر في التخصصات الهندسية أو العلمية؟",
            "اهتماماتك تشير إلى ميول إبداعية. ما رأيك في استكشاف تخصصات مثل التصميم أو الإعلام؟",
            "لاحظت أن لديك مهارات اجتماعية ممتازة. التخصصات في مجال العلوم الإنسانية قد تناسبك.",
            "مهاراتك التنظيمية قوية. هل فكرت في تخصصات إدارة الأعمال أو المحاسبة؟",
            "بناءً على شخصيتك العملية، التخصصات الطبية أو الهندسية التطبيقية قد تكون مناسبة لك."
        ]
        
        return {
            'response': random.choice(responses),
            'suggested_majors': self.get_suggested_majors(message),
            'follow_up_questions': self.generate_follow_up_questions()
        }
    
    def get_suggested_majors(self, user_message):
        """استخراج التخصصات المقترحة من رسالة المستخدم"""
        keywords = {
            'برمجة': ['هندسة الحاسب', 'علوم الحاسب'],
            'طب': ['الطب البشري', 'طب الأسنان', 'الصيدلة'],
            'هندسة': ['الهندسة المدنية', 'الهندسة الميكانيكية'],
            'فن': ['التصميم الجرافيكي', 'الفنون الجميلة'],
            'تجارة': ['إدارة الأعمال', 'المحاسبة', 'التسويق'],
        }
        
        suggestions = []
        for keyword, majors in keywords.items():
            if keyword in user_message.lower():
                suggestions.extend(majors)
        
        return suggestions[:3] if suggestions else ['تخصصات متنوعة']
    
    def generate_follow_up_questions(self):
        """توليد أسئلة متابعة"""
        questions = [
            "ما هي المواد الدراسية التي تستمتع بها أكثر؟",
            "هل تفضل العمل بشكل فردي أم جماعي؟",
            "ما هي هواياتك خارج الدراسة؟",
            "هل لديك أي خبرة عملية سابقة؟",
            "ما هي طموحاتك المهنية المستقبلية؟"
        ]
        
        return random.sample(questions, 2)

@login_required
@csrf_exempt
def chat_with_ai(request):
    """واجهة المحادثة مع الذكاء الاصطناعي"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            message = data.get('message', '')
            conversation_id = data.get('conversation_id')
            
            # إنشاء أو استرجاع المحادثة
            if conversation_id:
                conversation = AIConversation.objects.get(
                    id=conversation_id,
                    user=request.user
                )
            else:
                conversation = AIConversation.objects.create(
                    user=request.user,
                    title=message[:50]
                )
            
            # حفظ رسالة المستخدم
            user_message = AIMessage.objects.create(
                conversation=conversation,
                role='user',
                content=message
            )
            
            # الحصول على الرد من الذكاء الاصطناعي
            chat_service = AIChatService()
            ai_response = chat_service.get_response(message)
            
            # حفظ رد الذكاء الاصطناعي
            ai_message = AIMessage.objects.create(
                conversation=conversation,
                role='assistant',
                content=ai_response['response']
            )
            
            return JsonResponse({
                'success': True,
                'conversation_id': conversation.id,
                'response': ai_response['response'],
                'suggested_majors': ai_response['suggested_majors'],
                'follow_up_questions': ai_response['follow_up_questions']
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            })
    
    return JsonResponse({'success': False, 'error': 'Method not allowed'})

@login_required
def get_conversations(request):
    """الحصول على محادثات المستخدم"""
    conversations = AIConversation.objects.filter(
        user=request.user
    ).order_by('-updated_at')
    
    conversations_data = []
    for conv in conversations:
        conversations_data.append({
            'id': conv.id,
            'title': conv.title,
            'updated_at': conv.updated_at.strftime('%Y-%m-%d %H:%M'),
            'message_count': conv.messages.count()
        })
    
    return JsonResponse({
        'success': True,
        'conversations': conversations_data
    })