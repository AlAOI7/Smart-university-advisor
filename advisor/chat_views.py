# advisor/chat_views.py

import random
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
import json
import logging
from .models import AIConversation, AIMessage
from .gemini_service import GeminiService
from majors.models import Major

logger = logging.getLogger(__name__)

class AIChatService:
    def __init__(self):
        # استخدام Gemini بدلاً من OpenAI
        self.gemini = GeminiService()
        
    def get_response(self, message, context=None):
        """الحصول على رد من نموذج الذكاء الاصطناعي"""
        
        # استخدام Gemini للحصول على رد ذكي
        if self.gemini.is_configured:
            try:
                # بناء السياق من قاعدة البيانات
                enhanced_context = self._build_enhanced_context(context)
                
                # الحصول على رد من Gemini
                ai_response = self.gemini.chat_response(message, enhanced_context)
                
                # استخراج التخصصات من الرد
                suggested_majors = self._extract_majors_from_response(ai_response)
                
                # توليد أسئلة متابعة ذكية
                follow_up = self._generate_smart_follow_up(message, ai_response)
                
                return {
                    'response': ai_response,
                    'suggested_majors': suggested_majors,
                    'follow_up_questions': follow_up,
                    'ai_powered': True
                }
            except Exception as e:
                logger.error(f"خطأ في Gemini Chat: {str(e)}")
                # الرجوع للنظام المحاكي
        
        # النظام المحاكي (الأصلي)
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
            'follow_up_questions': self.generate_follow_up_questions(),
            'ai_powered': False
        }
    
    def _build_enhanced_context(self, context):
        """بناء سياق محسن من قاعدة البيانات"""
        enhanced = {}
        
        if context:
            enhanced.update(context)
        
        # إضافة معلومات عن التخصصات المتوفرة
        try:
            majors = Major.objects.all()[:10]
            major_names = [m.name for m in majors]
            enhanced['available_majors'] = major_names
        except:
            pass
        
        return enhanced
    
    def _extract_majors_from_response(self, response_text):
        """استخراج أسماء التخصصات from الرد"""
        # محاولة العثور على أسماء تخصصات في النص
        try:
            majors = Major.objects.all()
            mentioned_majors = []
            
            for major in majors:
                if major.name in response_text:
                    mentioned_majors.append(major.name)
            
            return mentioned_majors[:5] if mentioned_majors else []
        except:
            return []
    
    def _generate_smart_follow_up(self, user_message, ai_response):
        """توليد أسئلة متابعة ذكية بناءً على السياق"""
        questions = [
            "هل تريد معرفة المزيد عن متطلبات هذا التخصص؟",
            "ما هو أسلوب التعلم المفضل لديك؟",
            "هل لديك أي تحفظات أو مخاوف بخصوص هذا التخصص؟",
            "هل تفضل دراسة التخصصات النظرية أم العملية؟"
        ]
        
        return random.sample(questions, min(2, len(questions)))
    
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
        
        return suggestions[:3] if suggestions else []
    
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
            
            # بناء سياق من المحادثة السابقة
            context = {
                'conversation_history': [
                    {'role': msg.role, 'content': msg.content}
                    for msg in conversation.messages.all()[:10]
                ]
            }
            
            # الحصول على الرد من الذكاء الاصطناعي
            chat_service = AIChatService()
            ai_response = chat_service.get_response(message, context)
            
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
                'suggested_majors': ai_response.get('suggested_majors', []),
                'follow_up_questions': ai_response.get('follow_up_questions', []),
                'ai_powered': ai_response.get('ai_powered', False)
            })
            
        except Exception as e:
            logger.error(f"خطأ في الدردشة: {str(e)}")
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