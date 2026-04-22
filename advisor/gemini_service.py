# advisor/gemini_service.py
# Uses the new google-genai SDK (replaces deprecated google-generativeai)

try:
    from google import genai
    from google.genai import types
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    genai = None
    types = None

from django.conf import settings
import json
from typing import Dict, List, Optional
import logging

from .training_examples import format_examples_for_prompt, get_examples_for_language
from .rule_based_ai import RuleBasedAI

logger = logging.getLogger(__name__)


class GeminiService:
    """
    Central service for communicating with Google Gemini API.
    Uses the new google-genai SDK (google.genai).
    """

    MODEL_NAME = 'gemini-2.5-flash'

    def __init__(self):
        """Initialize Gemini service"""
        self._fallback_ai = RuleBasedAI()

        if not GEMINI_AVAILABLE:
            logger.warning("google-genai library not installed. Using RuleBasedAI fallback.")
            self.client = None
            self.is_configured = False
            return

        try:
            api_key = getattr(settings, 'GEMINI_API_KEY', '')
            if not api_key or api_key == 'your_api_key_here':
                logger.warning("GEMINI_API_KEY not configured. Using RuleBasedAI fallback.")
                self.client = None
                self.is_configured = False
            else:
                self.client = genai.Client(api_key=api_key)
                self.is_configured = True
                logger.info("Gemini API (google-genai) configured successfully")
        except Exception as e:
            logger.error(f"Error configuring Gemini: {str(e)}")
            self.client = None
            self.is_configured = False

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def generate_content(self, prompt: str) -> str:
        """Generate content from Gemini."""
        if not self.is_configured:
            return self._fallback_ai.chat(prompt)
        try:
            response = self.client.models.generate_content(
                model=self.MODEL_NAME,
                contents=prompt,
            )
            return response.text
        except Exception as e:
            logger.error(f"Gemini generate_content error: {e}")
            return self._fallback_ai.chat(prompt)

    def chat_response(self, message: str, context: Optional[Dict] = None) -> str:
        """
        Respond to a chat message from the user.
        Bilingual (Arabic/English), diagnostic, accurate.
        """
        if not self.is_configured:
            return self._get_fallback_chat_response(message)

        prompt = self._build_chat_prompt(message, context)
        try:
            response = self.client.models.generate_content(
                model=self.MODEL_NAME,
                contents=prompt,
            )
            return response.text
        except Exception as e:
            logger.error(f"Gemini chat error: {e}")
            return self._get_fallback_chat_response(message)

    def analyze_test_results(self, user_answers: Dict) -> Dict:
        """Analyze personality test results using Gemini."""
        if not self.is_configured:
            return self._get_fallback_analysis()

        prompt = self._build_analysis_prompt(user_answers)
        try:
            response = self.client.models.generate_content(
                model=self.MODEL_NAME,
                contents=prompt,
            )
            return self._parse_analysis_response(response.text)
        except Exception as e:
            logger.error(f"Gemini analyze error: {e}")
            return self._get_fallback_analysis()

    def recommend_majors(self, personality_analysis: Dict, user_interests: List[str]) -> List[Dict]:
        """Recommend majors based on personality analysis."""
        if not self.is_configured:
            return self._get_fallback_recommendations()

        prompt = f"""
أنت مستشار أكاديمي خبير متخصص في إرشاد الطلاب لاختيار التخصص الجامعي الصحيح.

تحليل الشخصية:
{json.dumps(personality_analysis, ensure_ascii=False, indent=2)}

الاهتمامات:
{', '.join(user_interests)}

المطلوب:
قدم 5 تخصصات جامعية موصى بها مع:
1. اسم التخصص
2. نسبة التطابق (0-100%)
3. 3 أسباب واضحة للتوصية
4. المهارات المطلوبة
5. فرص العمل المتوقعة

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
            response = self.client.models.generate_content(
                model=self.MODEL_NAME,
                contents=prompt,
            )
            return self._parse_recommendations_response(response.text)
        except Exception as e:
            logger.error(f"Gemini recommend error: {e}")
            return self._get_fallback_recommendations()

    # ------------------------------------------------------------------
    # Prompt Builders
    # ------------------------------------------------------------------

    def _build_chat_prompt(self, message: str, context: Optional[Dict]) -> str:
        """Build bilingual, diagnostic, accurate chat prompt."""

        # Build conversation history
        history_str = ""
        if context and 'conversation_history' in context:
            history = context['conversation_history']
            if history:
                lines = []
                for msg in history[-10:]:
                    label = "الطالب" if msg['role'] == 'user' else "المستشار"
                    lines.append(f"{label}: {msg['content']}")
                history_str = "\n".join(lines)

        user_profile_str = ""
        if context and 'user_profile' in context:
            user_profile_str = f"\n\nمعلومات الطالب:\n{context['user_profile']}"

        prompt = f"""أنت مستشار أكاديمي ذكي ومتخصص في مساعدة الطلاب على اختيار التخصص الجامعي المناسب.
أنت تتحدث باللغتين العربية والإنجليزية حسب لغة الطالب.

مهمتك:
1. تشخيص شخصية الطالب (تحليلي، إبداعي، اجتماعي، تنظيمي، عملي) من خلال الحوار.
2. تحديد اهتماماته ومهاراته وتفضيلاته من خلال أسئلة ذكية.
3. اقتراح التخصصات الجامعية الأنسب له مع شرح دقيق للأسباب.
4. الرد دائماً بأسلوب ودي، مشجّع، ومهني.
5. إذا كانت المعلومات غير كافية، اطرح سؤالاً واحداً ذكياً لتكملة التشخيص.
6. تذكر ما قاله الطالب في المحادثة السابقة واستخدمه في تحليلك.

قواعد مهمة:
- رُد بنفس لغة الطالب (عربي ← عربي، إنجليزي ← إنجليزي).
- لا تعطِ قائمة طويلة دفعة واحدة — ركّز على 2-3 تخصصات مناسبة مع تبرير واضح.
- إذا ذكر الطالب مادة أو نشاطاً يحبه، استخدم ذلك مباشرةً في التشخيص.
- كن دقيقاً وعلمياً في التوصية، وليس عشوائياً.
{user_profile_str}

سجل المحادثة السابقة:
{history_str if history_str else "(محادثة جديدة)"}

رسالة الطالب الآن: {message}

ردّك:"""
        return prompt

    def _build_analysis_prompt(self, user_answers: Dict) -> str:
        """Build prompt for test result analysis with Few-Shot Examples."""
        language = self._detect_language(user_answers)
        examples = format_examples_for_prompt(language, max_examples=2)

        prompt = f"""أنت خبير في تحليل الشخصية والإرشاد المهني لطلاب الجامعات.

**مهمتك:** تحليل إجابات الطالب وتقديم توصيات دقيقة ومخصصة.

{examples}

الآن، حلّل إجابات الطالب التالية باستخدام نفس الأسلوب:

**بيانات الطالب:**
{json.dumps(user_answers, ensure_ascii=False, indent=2)}

**التحليل المطلوب:**
1. **نوع الشخصية**: حدد النوع السائد (تحليلي، إبداعي، اجتماعي، تنظيمي، عملي)
2. **نقاط القوة**: اذكر 5 نقاط قوة محددة مبنية على الإجابات
3. **الاهتمامات الرئيسية**: حدد أهم 3 مجالات اهتمام
4. **أسلوب التعلم المفضل**: وصف موجز
5. **بيئة الدراسة المناسبة**: وصف البيئة المثالية

**صيغة الإجابة (JSON):**
{{
  "personality_type": "نوع الشخصية",
  "strengths": ["نقطة قوة 1", "نقطة قوة 2", "نقطة قوة 3", "نقطة قوة 4", "نقطة قوة 5"],
  "interests": ["اهتمام 1", "اهتمام 2", "اهتمام 3"],
  "learning_style": "أسلوب التعلم",
  "suitable_environment": "وصف البيئة المناسبة"
}}
"""
        return prompt

    def _detect_language(self, data: Dict) -> str:
        data_str = json.dumps(data, ensure_ascii=False).lower()
        arabic_keywords = ['تحليلي', 'إبداعي', 'اجتماعي', 'علوم', 'هندسة', 'طب']
        english_keywords = ['analytical', 'creative', 'social', 'science', 'engineering', 'medicine']
        arabic_count = sum(1 for w in arabic_keywords if w in data_str)
        english_count = sum(1 for w in english_keywords if w in data_str)
        return "arabic" if arabic_count > english_count else "english"

    # ------------------------------------------------------------------
    # Response Parsers
    # ------------------------------------------------------------------

    def _parse_analysis_response(self, response_text: str) -> Dict:
        try:
            # Strip markdown code fences if present
            text = response_text.strip()
            if text.startswith('```'):
                text = text.split('```')[1]
                if text.startswith('json'):
                    text = text[4:]
            start = text.find('{')
            end = text.rfind('}') + 1
            if start != -1 and end > start:
                return json.loads(text[start:end])
        except Exception:
            pass
        return {
            'personality_type': 'متوازن',
            'strengths': ['القدرة على التعلم', 'التكيف', 'حل المشكلات', 'التواصل', 'الإبداع'],
            'interests': ['اهتمامات متنوعة'],
            'learning_style': 'مرن ومتعدد',
            'suitable_environment': response_text[:200]
        }

    def _parse_recommendations_response(self, response_text: str) -> List[Dict]:
        try:
            text = response_text.strip()
            if text.startswith('```'):
                text = text.split('```')[1]
                if text.startswith('json'):
                    text = text[4:]
            start = text.find('{')
            end = text.rfind('}') + 1
            if start != -1 and end > start:
                data = json.loads(text[start:end])
                return data.get('recommendations', [])
        except Exception:
            pass
        return self._get_fallback_recommendations()

    # ------------------------------------------------------------------
    # Fallback Methods
    # ------------------------------------------------------------------

    def _get_fallback_chat_response(self, message: str) -> str:
        return self._fallback_ai.chat(message)

    def _get_fallback_analysis(self) -> Dict:
        result = self._fallback_ai.analyze({})
        pa = result.get('personality_analysis', {})
        return {
            'personality_type': pa.get('personality_type', 'متوازن'),
            'strengths': pa.get('strengths', ['التعلم المستمر', 'حل المشكلات', 'التكيف']),
            'interests': pa.get('top_interests', ['التكنولوجيا', 'العلوم']),
            'learning_style': pa.get('learning_style', 'مرن ومتنوع'),
            'suitable_environment': pa.get('suitable_environment', 'بيئة أكاديمية متنوعة')
        }

    def _get_fallback_recommendations(self) -> List[Dict]:
        return [
            {
                'major_name': 'علوم الحاسب / Computer Science',
                'match_percentage': 80,
                'reasons': ['مجال تقني حيوي', 'فرص عمل عالمية واسعة', 'رواتب تنافسية'],
                'required_skills': ['البرمجة', 'التفكير المنطقي', 'الرياضيات'],
                'career_opportunities': ['مهندس برمجيات', 'عالم بيانات', 'مهندس ذكاء اصطناعي']
            },
            {
                'major_name': 'إدارة الأعمال / Business Administration',
                'match_percentage': 75,
                'reasons': ['مجال شامل ومتنوع', 'مهارات قابلة للتطبيق في كل الصناعات', 'فرص ريادة أعمال'],
                'required_skills': ['التخطيط', 'التواصل', 'القيادة'],
                'career_opportunities': ['مدير', 'رائد أعمال', 'محلل أعمال']
            },
            {
                'major_name': 'الطب البشري / Medicine',
                'match_percentage': 72,
                'reasons': ['مهنة إنسانية وعلمية', 'طلب دائم في سوق العمل', 'استقرار مهني'],
                'required_skills': ['العلوم', 'التعاطف', 'الدقة'],
                'career_opportunities': ['طبيب', 'باحث', 'متخصص طبي']
            },
            {
                'major_name': 'الهندسة / Engineering',
                'match_percentage': 70,
                'reasons': ['عملي وتحليلي معاً', 'تطبيقات واسعة', 'مدفوع بالابتكار'],
                'required_skills': ['الرياضيات', 'الفيزياء', 'حل المشكلات'],
                'career_opportunities': ['مهندس مدني', 'مهندس ميكانيكي', 'مدير مشاريع']
            },
            {
                'major_name': 'التصميم الجرافيكي / Graphic Design',
                'match_percentage': 68,
                'reasons': ['إبداع ومهارة', 'سوق رقمي متنامٍ', 'استقلالية مهنية'],
                'required_skills': ['أدوات التصميم', 'الإبداع', 'التواصل البصري'],
                'career_opportunities': ['مصمم', 'متخصص علامة تجارية', 'مصمم UI/UX']
            },
        ]
