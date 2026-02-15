# advisor/training_examples.py
"""
أمثلة تدريبية لتحسين أداء نموذج AI
Training Examples for AI Model Enhancement

يحتوي على أمثلة Few-Shot Learning بالعربي والإنجليزي
Contains Few-Shot Learning examples in Arabic and English
"""

# ============================================
# أمثلة تحليل الشخصية - عربي
# Personality Analysis Examples - Arabic
# ============================================

ARABIC_PERSONALITY_EXAMPLES = [
    {
        "input": {
            "personality_scores": {
                "تحليلي": 9,
                "إبداعي": 3,
                "اجتماعي": 2,
                "تنظيمي": 7,
                "عملي": 5
            },
            "interests": {
                "العلوم": 8,
                "التكنولوجيا": 9,
                "الهندسة": 7,
                "الرياضيات": 8,
                "الطب": 2
            }
        },
        "output": {
            "personality_type": "تحليلي",
            "strengths": [
                "التفكير المنطقي والنقدي",
                "حل المشكلات المعقدة",
                "التحليل الدقيق للبيانات",
                "القدرة على التركيز لفترات طويلة",
                "مهارات رياضية قوية"
            ],
            "interests": ["العلوم", "التكنولوجيا", "الرياضيات"],
            "recommended_majors": [
                {
                    "name": "علوم الحاسب",
                    "match_percentage": 95,
                    "reasons": [
                        "يتطلب تفكير تحليلي ومنطقي قوي",
                        "يناسب محبي التكنولوجيا والرياضيات",
                        "يوفر فرص عمل واسعة ومتنوعة"
                    ]
                },
                {
                    "name": "هندسة البرمجيات",
                    "match_percentage": 92,
                    "reasons": [
                        "يجمع بين التحليل والتطبيق العملي",
                        "يناسب الشخصيات المنظمة",
                        "طلب عالي في سوق العمل"
                    ]
                }
            ]
        }
    },
    {
        "input": {
            "personality_scores": {
                "تحليلي": 4,
                "إبداعي": 9,
                "اجتماعي": 7,
                "تنظيمي": 3,
                "عملي": 5
            },
            "interests": {
                "الفنون": 9,
                "التصميم": 8,
                "الإعلام": 7,
                "الأدب": 6,
                "التكنولوجيا": 5
            }
        },
        "output": {
            "personality_type": "إبداعي",
            "strengths": [
                "التفكير الإبداعي والابتكاري",
                "القدرة على التعبير الفني",
                "مهارات تواصل اجتماعي جيدة",
                "رؤية فريدة للأشياء",
                "القدرة على العمل في بيئات ديناميكية"
            ],
            "interests": ["الفنون", "التصميم", "الإعلام"],
            "recommended_majors": [
                {
                    "name": "التصميم الجرافيكي",
                    "match_percentage": 93,
                    "reasons": [
                        "يحتاج إبداع وخيال واسع",
                        "يجمع بين الفن والتكنولوجيا",
                        "فرص عمل متنوعة في الوكالات والشركات"
                    ]
                },
                {
                    "name": "الإعلام الرقمي",
                    "match_percentage": 88,
                    "reasons": [
                        "يناسب الشخصيات الإبداعية الاجتماعية",
                        "مجال متطور ومتجدد",
                        "يتيح التعبير عن الأفكار بطرق مبتكرة"
                    ]
                }
            ]
        }
    },
    {
        "input": {
            "personality_scores": {
                "تحليلي": 5,
                "إبداعي": 4,
                "اجتماعي": 9,
                "تنظيمي": 6,
                "عملي": 7
            },
            "interests": {
                "الطب": 8,
                "العلوم": 6,
                "التواصل": 9,
                "المساعدة الاجتماعية": 8,
                "التعليم": 7
            }
        },
        "output": {
            "personality_type": "اجتماعي",
            "strengths": [
                "مهارات تواصل ممتازة",
                "التعاطف مع الآخرين",
                "القدرة على العمل ضمن فريق",
                "حب مساعدة الناس",
                "مهارات استماع فعالة"
            ],
            "interests": ["الطب", "التواصل", "المساعدة الاجتماعية"],
            "recommended_majors": [
                {
                    "name": "التمريض",
                    "match_percentage": 91,
                    "reasons": [
                        "يتطلب تعامل مباشر مع الناس",
                        "يتيح مساعدة المرضى والعائلات",
                        "مهنة إنسانية ذات قيمة عالية"
                    ]
                },
                {
                    "name": "علم النفس",
                    "match_percentage": 89,
                    "reasons": [
                        "يناسب من يحب فهم الآخرين",
                        "يجمع بين العلم والتطبيق الاجتماعي",
                        "فرص عمل في مجالات متنوعة"
                    ]
                }
            ]
        }
    },
    {
        "input": {
            "personality_scores": {
                "تحليلي": 6,
                "إبداعي": 3,
                "اجتماعي": 5,
                "تنظيمي": 9,
                "عملي": 8
            },
            "interests": {
                "التجارة": 8,
                "المال والأعمال": 9,
                "الإدارة": 7,
                "القانون": 6,
                "الاقتصاد": 7
            }
        },
        "output": {
            "personality_type": "تنظيمي",
            "strengths": [
                "التخطيط والتنظيم الممتاز",
                "الانتباه للتفاصيل",
                "الالتزام والمسؤولية",
                "إدارة الوقت بكفاءة",
                "القدرة على اتخاذ قرارات محسوبة"
            ],
            "interests": ["التجارة", "المال والأعمال", "الإدارة"],
            "recommended_majors": [
                {
                    "name": "إدارة الأعمال",
                    "match_percentage": 94,
                    "reasons": [
                        "يحتاج مهارات تنظيمية عالية",
                        "يوفر فرص قيادية ومالية",
                        "مجال واسع ومتنوع"
                    ]
                },
                {
                    "name": "المحاسبة",
                    "match_percentage": 90,
                    "reasons": [
                        "يتطلب دقة وتنظيم",
                        "مهنة مستقرة ومطلوبة",
                        "يناسب محبي الأرقام والتحليل المالي"
                    ]
                }
            ]
        }
    },
    {
        "input": {
            "personality_scores": {
                "تحليلي": 5,
                "إبداعي": 5,
                "اجتماعي": 4,
                "تنظيمي": 6,
                "عملي": 9
            },
            "interests": {
                "الهندسة": 9,
                "البناء": 8,
                "التكنولوجيا": 7,
                "الميكانيكا": 8,
                "التطبيق العملي": 9
            }
        },
        "output": {
            "personality_type": "عملي",
            "strengths": [
                "مهارات عملية وتطبيقية قوية",
                "القدرة على حل المشاكل الواقعية",
                "التعلم من خلال التجربة",
                "العمل اليدوي والتقني",
                "التفكير العملي والواقعي"
            ],
            "interests": ["الهندسة", "البناء", "الميكانيكا"],
            "recommended_majors": [
                {
                    "name": "الهندسة الميكانيكية",
                    "match_percentage": 93,
                    "reasons": [
                        "يجمع بين النظري والتطبيق العملي",
                        "يتيح العمل على مشاريع ملموسة",
                        "فرص عمل في صناعات متعددة"
                    ]
                },
                {
                    "name": "الهندسة المدنية",
                    "match_percentage": 89,
                    "reasons": [
                        "يناسب محبي البناء والإنشاءات",
                        "تأثير واضح ومباشر على المجتمع",
                        "مشاريع عملية كبيرة"
                    ]
                }
            ]
        }
    }
]

# ============================================
# Personality Analysis Examples - English
# ============================================

ENGLISH_PERSONALITY_EXAMPLES = [
    {
        "input": {
            "personality_scores": {
                "analytical": 9,
                "creative": 3,
                "social": 2,
                "organized": 7,
                "practical": 5
            },
            "interests": {
                "science": 8,
                "technology": 9,
                "engineering": 7,
                "mathematics": 8,
                "medicine": 2
            }
        },
        "output": {
            "personality_type": "analytical",
            "strengths": [
                "Logical and critical thinking",
                "Complex problem solving",
                "Data analysis precision",
                "Long-term focus ability",
                "Strong mathematical skills"
            ],
            "interests": ["science", "technology", "mathematics"],
            "recommended_majors": [
                {
                    "name": "Computer Science",
                    "match_percentage": 95,
                    "reasons": [
                        "Requires strong analytical and logical thinking",
                        "Perfect for tech and math enthusiasts",
                        "Wide range of career opportunities"
                    ]
                },
                {
                    "name": "Software Engineering",
                    "match_percentage": 92,
                    "reasons": [
                        "Combines analysis with practical application",
                        "Suits organized personalities",
                        "High demand in job market"
                    ]
                }
            ]
        }
    },
    {
        "input": {
            "personality_scores": {
                "analytical": 4,
                "creative": 9,
                "social": 7,
                "organized": 3,
                "practical": 5
            },
            "interests": {
                "arts": 9,
                "design": 8,
                "media": 7,
                "literature": 6,
                "technology": 5
            }
        },
        "output": {
            "personality_type": "creative",
            "strengths": [
                "Creative and innovative thinking",
                "Artistic expression ability",
                "Good social communication skills",
                "Unique perspective on things",
                "Thrives in dynamic environments"
            ],
            "interests": ["arts", "design", "media"],
            "recommended_majors": [
                {
                    "name": "Graphic Design",
                    "match_percentage": 93,
                    "reasons": [
                        "Requires creativity and imagination",
                        "Combines art with technology",
                        "Diverse opportunities in agencies and companies"
                    ]
                },
                {
                    "name": "Digital Media",
                    "match_percentage": 88,
                    "reasons": [
                        "Perfect for creative social personalities",
                        "Evolving and dynamic field",
                        "Allows innovative idea expression"
                    ]
                }
            ]
        }
    },
    {
        "input": {
            "personality_scores": {
                "analytical": 5,
                "creative": 4,
                "social": 9,
                "organized": 6,
                "practical": 7
            },
            "interests": {
                "medicine": 8,
                "science": 6,
                "communication": 9,
                "social_help": 8,
                "education": 7
            }
        },
        "output": {
            "personality_type": "social",
            "strengths": [
                "Excellent communication skills",
                "Empathy towards others",
                "Teamwork ability",
                "Passion for helping people",
                "Active listening skills"
            ],
            "interests": ["medicine", "communication", "social_help"],
            "recommended_majors": [
                {
                    "name": "Nursing",
                    "match_percentage": 91,
                    "reasons": [
                        "Requires direct people interaction",
                        "Allows helping patients and families",
                        "Humanitarian profession with high value"
                    ]
                },
                {
                    "name": "Psychology",
                    "match_percentage": 89,
                    "reasons": [
                        "Perfect for understanding others",
                        "Combines science with social application",
                        "Diverse career opportunities"
                    ]
                }
            ]
        }
    },
    {
        "input": {
            "personality_scores": {
                "analytical": 6,
                "creative": 3,
                "social": 5,
                "organized": 9,
                "practical": 8
            },
            "interests": {
                "business": 8,
                "finance": 9,
                "management": 7,
                "law": 6,
                "economics": 7
            }
        },
        "output": {
            "personality_type": "organized",
            "strengths": [
                "Excellent planning and organization",
                "Attention to detail",
                "Commitment and responsibility",
                "Efficient time management",
                "Calculated decision-making ability"
            ],
            "interests": ["business", "finance", "management"],
            "recommended_majors": [
                {
                    "name": "Business Administration",
                    "match_percentage": 94,
                    "reasons": [
                        "Requires high organizational skills",
                        "Offers leadership and financial opportunities",
                        "Wide and diverse field"
                    ]
                },
                {
                    "name": "Accounting",
                    "match_percentage": 90,
                    "reasons": [
                        "Demands precision and organization",
                        "Stable and in-demand profession",
                        "Perfect for numbers and financial analysis lovers"
                    ]
                }
            ]
        }
    },
    {
        "input": {
            "personality_scores": {
                "analytical": 5,
                "creative": 5,
                "social": 4,
                "organized": 6,
                "practical": 9
            },
            "interests": {
                "engineering": 9,
                "construction": 8,
                "technology": 7,
                "mechanics": 8,
                "practical_application": 9
            }
        },
        "output": {
            "personality_type": "practical",
            "strengths": [
                "Strong practical and applied skills",
                "Real-world problem-solving ability",
                "Learning through experience",
                "Manual and technical work",
                "Practical and realistic thinking"
            ],
            "interests": ["engineering", "construction", "mechanics"],
            "recommended_majors": [
                {
                    "name": "Mechanical Engineering",
                    "match_percentage": 93,
                    "reasons": [
                        "Combines theory with practical application",
                        "Allows working on tangible projects",
                        "Career opportunities in multiple industries"
                    ]
                },
                {
                    "name": "Civil Engineering",
                    "match_percentage": 89,
                    "reasons": [
                        "Perfect for construction and building enthusiasts",
                        "Clear and direct impact on society",
                        "Large practical projects"
                    ]
                }
            ]
        }
    }
]

# ============================================
# دمج جميع الأمثلة
# Combined Examples
# ============================================

ALL_TRAINING_EXAMPLES = {
    "arabic": ARABIC_PERSONALITY_EXAMPLES,
    "english": ENGLISH_PERSONALITY_EXAMPLES
}


def get_examples_for_language(language="arabic"):
    """
    الحصول على الأمثلة حسب اللغة
    Get examples by language
    
    Args:
        language: "arabic" or "english"
    
    Returns:
        list: قائمة الأمثلة المناسبة
    """
    return ALL_TRAINING_EXAMPLES.get(language, ARABIC_PERSONALITY_EXAMPLES)


def format_examples_for_prompt(language="arabic", max_examples=3):
    """
    تنسيق الأمثلة لإضافتها في الـ prompt
    Format examples for inclusion in prompts
    
    Args:
        language: اللغة المطلوبة
        max_examples: عدد الأمثلة المطلوبة
    
    Returns:
        str: الأمثلة منسقة كنص
    """
    examples = get_examples_for_language(language)[:max_examples]
    
    formatted = ""
    for i, example in enumerate(examples, 1):
        if language == "arabic":
            formatted += f"\n### مثال {i}:\n"
            formatted += f"**المدخلات:**\n{example['input']}\n\n"
            formatted += f"**المخرجات المتوقعة:**\n{example['output']}\n\n"
        else:
            formatted += f"\n### Example {i}:\n"
            formatted += f"**Input:**\n{example['input']}\n\n"
            formatted += f"**Expected Output:**\n{example['output']}\n\n"
    
    return formatted
