# advisor/ai_service.py

import json
import random
from typing import List, Dict
from django.db.models import Q
from majors.models import Major
from tests.models import TestResult

class AIAdvisor:
    def __init__(self):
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
        
        # تحليل الشخصية
        personality_score = {}
        for trait, value in user_data.get('personality_scores', {}).items():
            personality_score[trait] = value
        
        # تحديد السمات المهيمنة
        dominant_traits = sorted(
            personality_score.items(),
            key=lambda x: x[1],
            reverse=True
        )[:2]
        
        # تحليل الاهتمامات
        interest_score = {}
        for interest, value in user_data.get('interests', {}).items():
            interest_score[interest] = value
        
        top_interests = sorted(
            interest_score.items(),
            key=lambda x: x[1],
            reverse=True
        )[:3]
        
        # البحث عن التخصصات المناسبة
        recommended_majors = self.find_matching_majors(
            dominant_traits,
            top_interests,
            user_data.get('academic_preferences', [])
        )
        
        # حساب نسب المطابقة
        matched_majors = []
        for major in recommended_majors:
            match_score = self.calculate_match_score(major, dominant_traits, top_interests)
            matched_majors.append({
                'major': major,
                'match_percentage': match_score,
                'reasons': self.generate_reasons(major, dominant_traits, top_interests)
            })
        
        # ترتيب حسب نسبة المطابقة
        matched_majors.sort(key=lambda x: x['match_percentage'], reverse=True)
        
        return {
            'personality_analysis': {
                'dominant_traits': dominant_traits,
                'personality_type': self.determine_personality_type(dominant_traits)
            },
            'interest_analysis': {
                'top_interests': top_interests,
                'interest_clusters': self.cluster_interests(top_interests)
            },
            'recommendations': matched_majors[:5],
            'suggested_skills': self.suggest_skills_to_develop(dominant_traits, top_interests)
        }
    
    def find_matching_majors(self, traits, interests, preferences):
        """البحث عن التخصصات المتطابقة"""
        majors = Major.objects.all()
        matched = []
        
        for major in majors:
            score = 0
            
            # مطابقة السمات الشخصية
            major_traits = [t.strip() for t in major.personality_types.split(',')]
            for trait, _ in traits:
                if trait in major_traits:
                    score += 2
            
            # مطابقة الاهتمامات
            for interest, _ in interests:
                if interest in major.description or interest in major.required_skills:
                    score += 1.5
            
            # مطابقة التفضيلات الأكاديمية
            for pref in preferences:
                if pref.lower() in major.study_nature.lower():
                    score += 1
            
            if score >= 3:
                matched.append(major)
        
        return matched
    
    def calculate_match_score(self, major, traits, interests):
        """حساب نسبة المطابقة"""
        base_score = 50
        
        # إضافة نقاط للسمات الشخصية
        major_traits = [t.strip() for t in major.personality_types.split(',')]
        for trait, value in traits:
            if trait in major_traits:
                base_score += (value * 5)
        
        # إضافة نقاط للاهتمامات
        for interest, value in interests:
            if interest in major.description or interest in major.required_skills:
                base_score += (value * 3)
        
        # ضبط النتيجة بين 0-100
        return min(100, max(0, base_score))
    
    def generate_reasons(self, major, traits, interests):
        """توليد أسباب التوصية"""
        reasons = []
        
        # أسباب بناءً على السمات الشخصية
        major_traits = [t.strip() for t in major.personality_types.split(',')]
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