# advisor/gemini_service.py

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    genai = None

from django.conf import settings
import json
from typing import Dict, List, Optional
import logging

from .training_examples import format_examples_for_prompt, get_examples_for_language

logger = logging.getLogger(__name__)

class GeminiService:
    """
    خدمة مركزية للتواصل مع Google Gemini API
    توفر وظائف لتحليل الاختبارات، توليد التوصيات، والدردشة
    """
    
    def __init__(self):
        """تهيئة خدمة Gemini"""
        # فحص توفر المكتبة أولاً
        if not GEMINI_AVAILABLE:
            logger.warning("google-generativeai library not installed. Using fallback system.")
            self.model = None
            self.is_configured = False
            return
        
        try:
            api_key = settings.GEMINI_API_KEY
            if not api_key or api_key == 'your_api_key_here':
                logger.warning("GEMINI_API_KEY غير مكون. سيتم استخدام النظام المحاكي.")
                self.model = None
                self.is_configured = False
            else:
                genai.configure(api_key=api_key)
                self.model = genai.GenerativeModel('gemini-pro')
                self.is_configured = True
                logger.info("تم تكوين Gemini API بنجاح")
        except Exception as e:
            logger.error(f"خطأ في تكوين Gemini: {str(e)}")
            self.model = None
            self.is_configured = False
    
    def generate_content(self, prompt: str) -> str:
        """
        توليد محتوى من Gemini
        
        Args:
            prompt: النص المراد إرساله للنموذج
            
        Returns:
            النص المولد من Gemini
        """
        if not self.is_configured:
            return self._get_fallback_response(prompt)
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            logger.error(f"خطأ في توليد المحتوى: {str(e)}")
            return self._get_fallback_response(prompt)
    
    def analyze_test_results(self, user_answers: Dict) -> Dict:
        """
        تحليل نتائج الاختبار باستخدام Gemini
        
        Args:
            user_answers: قاموس يحتوي على إجابات المستخدم
            
        Returns:
            قاموس يحتوي على التحليل الكامل
        """
        if not self.is_configured:
            return self._get_fallback_analysis()
        
        # بناء prompt مفصل للتحليل
        prompt = self._build_analysis_prompt(user_answers)
        
        try:
            response = self.model.generate_content(prompt)
            analysis_text = response.text
            
            # محاولة استخراج JSON من الرد
            return self._parse_analysis_response(analysis_text)
            
        except Exception as e:
            logger.error(f"خطأ في تحليل نتائج الاختبار: {str(e)}")
            return self._get_fallback_analysis()
    
    def recommend_majors(self, personality_analysis: Dict, user_interests: List[str]) -> List[Dict]:
        """
        التوصية بالتخصصات بناءً على تحليل الشخصية
        
        Args:
            personality_analysis: تحليل الشخصية
            user_interests: اهتمامات المستخدم
            
        Returns:
            قائمة التخصصات الموصى بها مع النسب والأسباب
        """
        if not self.is_configured:
            return self._get_fallback_recommendations()
        
        prompt = f"""
أنت مستشار أكاديمي خبير في توجيه الطلاب لاختيار التخصص الجامعي المناسب.

تحليل الشخصية:
{json.dumps(personality_analysis, ensure_ascii=False, indent=2)}

الاهتمامات:
{', '.join(user_interests)}

المطلوب:
قدّم 5 تخصصات جامعية موصى بها مع:
1. اسم التخصص
2. نسبة المطابقة (0-100%)
3. 3 أسباب واضحة للتوصية
4. المهارات المطلوبة
5. الفرص الوظيفية المتوقعة

قدم الإجابة بصيغة JSON كالتالي:
{{
  "recommendations": [
    {{
      "major_name": "اسم التخصص",
      "match_percentage": 95,
      "reasons": ["سبب 1", "سبب 2", "سبب 3"],
      "required_skills": ["مهارة 1", "مهارة 2"],
      "career_opportunities": ["وظيفة 1", "وظيفة 2"]
    }}
  ]
}}
"""
        
        try:
            response = self.model.generate_content(prompt)
            return self._parse_recommendations_response(response.text)
        except Exception as e:
            logger.error(f"خطأ في توليد التوصيات: {str(e)}")
            return self._get_fallback_recommendations()
    
    def chat_response(self, message: str, context: Optional[Dict] = None) -> str:
        """
        الرد على رسالة دردشة من المستخدم
        
        Args:
            message: رسالة المستخدم
            context: السياق (ملف المستخدم، تاريخ المحادثة، إلخ)
            
        Returns:
            رد الذكاء الاصطناعي
        """
        if not self.is_configured:
            return self._get_fallback_chat_response(message)
        
        # بناء prompt مع السياق
        prompt = self._build_chat_prompt(message, context)
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            logger.error(f"خطأ في الدردشة: {str(e)}")
            return self._get_fallback_chat_response(message)
    
    # === Helper Methods ===
    
    def _build_analysis_prompt(self, user_answers: Dict) -> str:
        """بناء prompt لتحليل نتائج الاختبار مع Few-Shot Examples"""
        
        # كشف اللغة من البيانات
        language = self._detect_language(user_answers)
        
        # الحصول على الأمثلة التدريبية
        examples = format_examples_for_prompt(language, max_examples=2)
        
        if language == "arabic":
            prompt = f"""
أنت خبير متخصص في تحليل الشخصية والتوجيه المهني للطلاب الجامعيين.

**مهمتك:** تحليل إجابات الطالب وتقديم توصيات دقيقة ومخصصة.

{examples}

الآن، قم بتحليل إجابات الطالب التالية بنفس الأسلوب:

**بيانات الطالب:**
{json.dumps(user_answers, ensure_ascii=False, indent=2)}

**التحليل المطلوب:**
1. **نوع الشخصية**: حدد النوع السائد (تحليلي، إبداعي، اجتماعي، تنظيمي، عملي)
2. **نقاط القوة**: اذكر 5 نقاط قوة محددة بناءً على الإجابات
3. **الاهتمامات الرئيسية**: حدد أهم 3 مجالات اهتمام
4. **أسلوب التعلم المفضل**: وصف مختصر
5. **البيئة الدراسية المناسبة**: وصف البيئة المثالية

**تنسيق الإجابة (JSON):**
{{
  "personality_type": "نوع الشخصية",
  "strengths": ["نقطة قوة 1", "نقطة قوة 2", "نقطة قوة 3", "نقطة قوة 4", "نقطة قوة 5"],
  "interests": ["اهتمام 1", "اهتمام 2", "اهتمام 3"],
  "learning_style": "أسلوب التعلم",
  "suitable_environment": "وصف البيئة المناسبة"
}}
"""
        else:  # English
            prompt = f"""
You are an expert in personality analysis and career guidance for university students.

**Your Task:** Analyze the student's answers and provide accurate, personalized recommendations.

{examples}

Now, analyze the following student's answers using the same approach:

**Student Data:**
{json.dumps(user_answers, ensure_ascii=False, indent=2)}

**Required Analysis:**
1. **Personality Type**: Identify the dominant type (analytical, creative, social, organized, practical)
2. **Strengths**: List 5 specific strengths based on the answers
3. **Main Interests**: Identify the top 3 areas of interest
4. **Preferred Learning Style**: Brief description
5. **Suitable Study Environment**: Description of the ideal environment

**Response Format (JSON):**
{{
  "personality_type": "personality type",
  "strengths": ["strength 1", "strength 2", "strength 3", "strength 4", "strength 5"],
  "interests": ["interest 1", "interest 2", "interest 3"],
  "learning_style": "learning style",
  "suitable_environment": "description of suitable environment"
}}
"""
        
        return prompt
    
    def _detect_language(self, data: Dict) -> str:
        """
        كشف اللغة من البيانات
        Detect language from data
        """
        # فحص المفاتيح في القاموس
        data_str = json.dumps(data, ensure_ascii=False).lower()
        
        # كلمات عربية شائعة
        arabic_keywords = ['تحليلي', 'إبداعي', 'اجتماعي', 'علوم', 'هندسة', 'طب']
        # كلمات إنجليزية شائعة
        english_keywords = ['analytical', 'creative', 'social', 'science', 'engineering', 'medicine']
        
        arabic_count = sum(1 for word in arabic_keywords if word in data_str)
        english_count = sum(1 for word in english_keywords if word in data_str)
        
        return "arabic" if arabic_count > english_count else "english"
    
    def _build_chat_prompt(self, message: str, context: Optional[Dict]) -> str:
        """بناء prompt للدردشة مع السياق"""
        context_str = ""
        if context:
            if 'user_profile' in context:
                context_str += f"\nمعلومات الطالب: {context['user_profile']}"
            if 'conversation_history' in context:
                context_str += f"\nتاريخ المحادثة: {context['conversation_history']}"
        
        prompt = f"""
أنت مستشار أكاديمي ذكي ومتخصص في مساعدة الطلاب على اختيار التخصص الجامعي المناسب.

{context_str}

رسالة الطالب: {message}

قدّم رداً مفيداً ومشجعاً يساعد الطالب في اتخاذ قراره. كن ودوداً ومحترفاً.
"""
        return prompt
    
    def _parse_analysis_response(self, response_text: str) -> Dict:
        """استخراج JSON من رد التحليل"""
        try:
            # محاولة إيجاد JSON في النص
            start = response_text.find('{')
            end = response_text.rfind('}') + 1
            if start != -1 and end > start:
                json_str = response_text[start:end]
                return json.loads(json_str)
        except:
            pass
        
        # إذا فشل، استخدم الرد كنص عادي
        return {
            'personality_type': 'متوازن',
            'strengths': ['قدرة على التعلم', 'التكيف'],
            'interests': ['اهتمامات متنوعة'],
            'learning_style': 'مرن',
            'suitable_environment': response_text[:200]
        }
    
    def _parse_recommendations_response(self, response_text: str) -> List[Dict]:
        """استخراج التوصيات من الرد"""
        try:
            start = response_text.find('{')
            end = response_text.rfind('}') + 1
            if start != -1 and end > start:
                json_str = response_text[start:end]
                data = json.loads(json_str)
                return data.get('recommendations', [])
        except:
            pass
        
        return self._get_fallback_recommendations()
    
    # === Fallback Methods (للاستخدام عند عدم توفر API) ===
    
    def _get_fallback_response(self, prompt: str) -> str:
        """رد افتراضي عند عدم توفر API"""
        return "عذراً، خدمة الذكاء الاصطناعي غير متوفرة حالياً. الرجاء المحاولة لاحقاً."
    
    def _get_fallback_analysis(self) -> Dict:
        """تحليل افتراضي"""
        return {
            'personality_type': 'متوازن',
            'strengths': ['التفكير المنطقي', 'العمل الجماعي', 'حل المشكلات'],
            'interests': ['التعلم المستمر', 'التكنولوجيا'],
            'learning_style': 'مرن ومتنوع',
            'suitable_environment': 'بيئة أكاديمية متنوعة'
        }
    
    def _get_fallback_recommendations(self) -> List[Dict]:
        """توصيات افتراضية"""
        return [
            {
                'major_name': 'علوم الحاسب',
                'match_percentage': 75,
                'reasons': ['مجال واسع', 'فرص عمل كثيرة', 'تطور مستمر'],
                'required_skills': ['التفكير المنطقي', 'حل المشكلات'],
                'career_opportunities': ['مبرمج', 'مطور تطبيقات', 'محلل بيانات']
            }
        ]
    
    def _get_fallback_chat_response(self, message: str) -> str:
        """رد افتراضي للدردشة"""
        responses = [
            "شكراً على سؤالك! أنصحك باستكشاف التخصصات المختلفة واختيار ما يتناسب مع ميولك.",
            "هذا سؤال ممتاز. من المهم أن تفكر في شغفك واهتماماتك عند اختيار التخصص.",
            "دعني أساعدك. ما هي المجالات التي تثير اهتمامك أكثر؟"
        ]
        import random
        return random.choice(responses)
