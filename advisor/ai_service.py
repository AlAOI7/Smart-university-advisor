# advisor/ai_service.py

import json
import random
from typing import List, Dict
from django.db.models import Q
from majors.models import Major
from tests.models import TestResult
from .gemini_service import GeminiService

class AIAdvisor:
    def __init__(self):
        # تهيئة خدمة Gemini
        self.gemini = GeminiService()
        
        self.personality_profiles = {
            'تحليلي': ['هندسة الحاسب', 'علوم الحاسب', 'الرياضيات', 'الفيزياء', 'الإحصاء'],
            'إبداعي': ['التصميم الجرافيكي', 'العمارة', 'الإعلام', 'الأدب الإنجليزي', 'الفنون الجميلة'],
            'اجتماعي': ['علم النفس', 'التربية', 'العمل الاجتماعي', 'التسويق', 'العلاقات العامة'],
            'تنظيمي': ['إدارة الأعمال', 'المحاسبة', 'التمويل', 'الإدارة العامة', 'القانون'],
            'عملي': ['الهندسة الميكانيكية', 'الهندسة الكهربائية', 'الطب', 'الصيدلة', 'التمريض'],
        }
        
        self.interest_weights = {
            'العلوم': ['الكيمياء', 'الأحياء', 'الفيزياء', 'البيولوجيا', 'الجيولوجيا'],
            'التكنولوجيا': ['هندسة الحاسب', 'علوم الحاسب', 'هندسة الشبكات', 'الأمن السيبراني', 'الذكاء الاصطناعي'],
            'الهندسة': ['الهندسة المدنية', 'الهندسة الميكانيكية', 'الهندسة الكهربائية', 'الهندسة الكيميائية'],
            'الرياضيات': ['الرياضيات', 'الإحصاء', 'بحوث العمليات', 'الرياضيات المالية'],
            'الطب': ['الطب البشري', 'طب الأسنان', 'الصيدلة', 'التمريض', 'التغذية'],
        }
    
    def analyze_user_profile(self, user_data: Dict) -> Dict:
        """تحليل ملف المستخدم وإرجاع توصيات مخصصة"""
        
        # استخدام Gemini للتحليل إذا كان متوفراً
        if self.gemini.is_configured:
            try:
                # تحليل البيانات باستخدام Gemini
                gemini_analysis = self.gemini.analyze_test_results(user_data)
                
                # استخراج الاهتمامات من التحليل
                interests = gemini_analysis.get('interests', [])
                interests_with_scores = [(interest, 1.0) for interest in interests]
                
                # توليد التوصيات باستخدام Gemini
                gemini_recommendations = self.gemini.recommend_majors(
                    gemini_analysis, 
                    interests
                )
                
                # تحويل توصيات Gemini إلى التنسيق المناسب
                matched_majors = []
                for rec in gemini_recommendations[:5]:
                    matched_majors.append({
                        'major_name': rec['major_name'],
                        'match_percentage': rec['match_percentage'],
                        'reasons': rec['reasons'],
                        'required_skills': rec.get('required_skills', []),
                        'career_opportunities': rec.get('career_opportunities', [])
                    })
                
                return {
                    'personality_analysis': {
                        'personality_type': gemini_analysis.get('personality_type', 'متوازن'),
                        'strengths': gemini_analysis.get('strengths', []),
                        'learning_style': gemini_analysis.get('learning_style', '')
                    },
                    'interest_analysis': {
                        'top_interests': interests_with_scores,
                        'suitable_environment': gemini_analysis.get('suitable_environment', '')
                    },
                    'recommendations': matched_majors,
                    'suggested_skills': self.suggest_skills_to_develop([], interests_with_scores),
                    'ai_powered': True
                }
            except Exception as e:
                import logging
                logging.error(f"خطأ في استخدام Gemini: {str(e)}")
                # الرجوع للنظام التقليدي
        
        # النظام التقليدي (عند عدم توفر Gemini أو حدوث خطأ)
        # استخراج البيانات
        personality_scores = user_data.get('personality_scores', {})
        interests_data = user_data.get('interests', {})
        
        # تحليل نوع الشخصية
        traits = list(personality_scores.items())
        if not traits:
            traits = [('عام', 5)]
        
        personality_type = self.determine_personality_type(traits)
        
        # البحث عن التخصصات المتطابقة
        interests_list = [k for k, v in interests_data.items() if v > 5]
        matched_majors = self.find_matching_majors(traits, interests_data, user_data.get('academic_preferences', []))
        
        # حساب نسب المطابقة
        recommendations = []
        for major in matched_majors[:5]:
            match_score = self.calculate_match_score(major, traits, interests_data)
            reasons = self.generate_reasons(major, traits, interests_data)
            
            recommendations.append({
                'name': major.name,
                'match_percentage': match_score,
                'reasons': reasons,
                'description': major.description
            })
        
        # إذا لم يتم العثور على تطابقات، اقترح تخصصات عامة
        if not recommendations:
            from majors.models import Major
            top_majors = Major.objects.all()[:5]
            recommendations = [
                {
                    'name': major.name,
                    'match_percentage': 70,
                    'reasons': ['تخصص شائع ومطلوب', 'فرص عمل جيدة'],
                    'description': major.description
                }
                for major in top_majors
            ]
        
        return {
            'personality_analysis': {
                'personality_type': personality_type,
                'dominant_traits': dict(traits[:3]) if len(traits) >= 3 else dict(traits),
                'top_interests': interests_list
            },
            'recommendations': recommendations,
            'interest_analysis': interests_data,
            'suggested_skills': ['مهارات التعلم الذاتي', 'التفكير النقدي', 'حل المشكلات']
        }
        
    def find_matching_majors(self, traits, interests, preferences):
        """البحث عن التخصصات المتطابقة"""
        majors = Major.objects.all()
        matched = []
        
        for major in majors:
            score = 0
            
            # مطابقة السمات الشخصية
            # استخدام category و description بدلاً من personality_types غير الموجود
            major_traits = [major.category.name if major.category else 'عام']
            for trait, _ in traits:
                if trait in major_traits:
                    score += 2
            
            # مطابقة الاهتمامات
            for interest, _ in interests:
                if interest in major.description or interest in major.job_opportunities:
                    score += 1.5
            
            # مطابقة التفضيلات الأكاديمية
            for pref in preferences:
                if pref.lower() in major.description.lower():
                    score += 1
            
            if score >= 3:
                matched.append(major)
        
        return matched
    
    def calculate_match_score(self, major, traits, interests):
        """حساب نسبة المطابقة"""
        base_score = 50
        
        # إضافة نقاط للسمات الشخصية
        # استخدام category بدلاً من personality_types
        major_traits = [major.category.name if major.category else 'عام']
        for trait, value in traits:
            if trait in major_traits:
                base_score += (value * 5)
        
        # إضافة نقاط للاهتمامات
        for interest, value in interests:
            if interest in major.description or interest in major.job_opportunities:
                base_score += (value * 3)
        
        # ضبط النتيجة بين 0-100
        return min(100, max(0, base_score))
    
    def generate_reasons(self, major, traits, interests):
        """توليد أسباب التوصية"""
        reasons = []
        
        # أسباب بناءً على السمات الشخصية
        # استخدام category بدلاً من personality_types
        major_traits = [major.category.name if major.category else 'عام']
        for trait, _ in traits:
            if trait in major_traits:
                reasons.append(f"يناسب شخصيتك {trait}")
        
        # أسباب بناءً على الاهتمامات
        for interest, _ in interests:
            if interest in major.description:
                reasons.append(f"يتناسب مع اهتمامك بـ{interest}")
        
        return reasons[:3]
    
    def determine_personality_type(self, traits):
        """تحديد نوع الشخصية"""
        trait_names = [t[0] for t in traits]
        
        if 'تحليلي' in trait_names and 'تنظيمي' in trait_names:
            return "الشخصية التحليلية التنظيمية"
        elif 'إبداعي' in trait_names and 'اجتماعي' in trait_names:
            return "الشخصية الإبداعية الاجتماعية"
        elif 'عملي' in trait_names and 'تحليلي' in trait_names:
            return "الشخصية العملية التحليلية"
        else:
            return "الشخصية المتوازنة"
    
    def cluster_interests(self, interests):
        """تجميع الاهتمامات في مجموعات"""
        clusters = {
            'علمية': ['العلوم', 'الرياضيات', 'الفيزياء', 'الكيمياء'],
            'تقنية': ['التكنولوجيا', 'البرمجة', 'الذكاء الاصطناعي'],
            'إنسانية': ['الأدب', 'الفنون', 'التاريخ', 'اللغات'],
            'طبية': ['الطب', 'الصيدلة', 'التمريض'],
            'إدارية': ['التجارة', 'الإدارة', 'المحاسبة'],
        }
        
        user_clusters = {}
        for cluster, cluster_interests in clusters.items():
            for interest, score in interests:
                if interest in cluster_interests:
                    if cluster not in user_clusters:
                        user_clusters[cluster] = 0
                    user_clusters[cluster] += score
        
        return user_clusters
    
    def suggest_skills_to_develop(self, traits, interests):
        """اقتراح مهارات للتطوير"""
        suggestions = []
        
        skill_map = {
            'تحليلي': ['التفكير النقدي', 'تحليل البيانات', 'حل المشكلات المعقدة'],
            'إبداعي': ['التفكير الإبداعي', 'التصميم', 'الابتكار'],
            'اجتماعي': ['التواصل الفعال', 'العمل الجماعي', 'القيادة'],
            'تنظيمي': ['التخطيط', 'إدارة الوقت', 'التنظيم'],
            'عملي': ['المهارات التقنية', 'التطبيق العملي', 'الصيانة'],
        }
        
        for trait, _ in traits:
            if trait in skill_map:
                suggestions.extend(skill_map[trait])
        
        return list(set(suggestions))[:5]