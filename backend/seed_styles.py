from sqlalchemy.orm import Session
from app.core.database import SessionLocal
# Import models to register them with SQLAlchemy
from app.models.user import User
from app.models.style import StyleProfile
from app.models.work import Work
from app.models.template import Template

def seed_styles():
    db = SessionLocal()
    try:
        # 1. Delete existing styles
        print("Deleting existing styles...")
        db.query(StyleProfile).delete()
        db.commit()

        # 2. Define new styles with detailed DNA
        styles_data = [
            {
                "name": "通用大众",
                "profile_data": {
                    "base_profile": {
                        "writing_style_summary": "语气平和，用词规范，适合大多数日常写作场景。",
                        "personal_tags": ["日常", "生活", "记录", "朴实"],
                        "radar_chart": {
                            "rationality": 50,
                            "humor": 30,
                            "rhetoric": 30,
                            "interactivity": 50,
                            "depth": 40
                        }
                    },
                    "language_style": {
                        "sentence_structure": "长短句结合，通顺流畅，结构清晰。",
                        "vocabulary": "通俗易懂，常用词汇为主，避免生僻词。",
                        "tone": "平和、客观、亲切，像邻家朋友。",
                        "rhetoric": "少用复杂的修辞，偶用比喻，朴实无华。"
                    },
                    "content_structure": {
                        "opening": "直接切入主题，或用简单的背景铺垫。",
                        "narrative_perspective": "第三人称或第一人称均可，视角平视。",
                        "ending": "自然结尾，进行简单的总结或展望。"
                    },
                    "emotional_tone": {
                        "base_tone": "中性偏暖",
                        "emotional_intensity": "适中，不过分煽情。"
                    },
                    "writing_advice": "保持语言平实，逻辑清晰，不要使用过于生僻的词汇，注重可读性。"
                }
            },
            {
                "name": "专业职场",
                "profile_data": {
                    "base_profile": {
                        "writing_style_summary": "客观严谨，逻辑性强，适合工作汇报、商务邮件。",
                        "personal_tags": ["高效", "专业", "逻辑", "商务"],
                        "radar_chart": {
                            "rationality": 90,
                            "humor": 10,
                            "rhetoric": 20,
                            "interactivity": 30,
                            "depth": 80
                        }
                    },
                    "language_style": {
                        "sentence_structure": "逻辑严密，多用复句和关联词，层次分明。",
                        "vocabulary": "专业术语，商务用语，准确精炼。",
                        "tone": "冷静、理性、自信、权威。",
                        "rhetoric": "极少使用修辞，强调用数据和事实说话。"
                    },
                    "content_structure": {
                        "opening": "开门见山，直接陈述目的或结论（结论先行）。",
                        "narrative_perspective": "客观视角，去个人化。",
                        "ending": "明确的行动呼吁（Call to Action）或下一步计划。"
                    },
                    "emotional_tone": {
                        "base_tone": "严肃",
                        "emotional_intensity": "低，克制情感表达。"
                    },
                    "writing_advice": "遵循金字塔原理，结论先行，以上统下。用词要精准，避免模糊不清的表达。"
                }
            },
            {
                "name": "幽默风趣",
                "profile_data": {
                    "base_profile": {
                        "writing_style_summary": "轻松活泼，善用梗和夸张，适合社交媒体互动。",
                        "personal_tags": ["段子手", "搞笑", "玩梗", "轻松"],
                        "radar_chart": {
                            "rationality": 30,
                            "humor": 95,
                            "rhetoric": 60,
                            "interactivity": 90,
                            "depth": 30
                        }
                    },
                    "language_style": {
                        "sentence_structure": "短促有力，跳跃性强，反转多。",
                        "vocabulary": "网络热梗，俚语，夸张词汇，口语化。",
                        "tone": "戏谑、自嘲、调皮、不正经。",
                        "rhetoric": "大量使用夸张、反讽、比喻、双关。"
                    },
                    "content_structure": {
                        "opening": "制造悬念，或者抛出一个反常识的观点/段子。",
                        "narrative_perspective": "第一人称，强烈的个人色彩。",
                        "ending": "神转折，或者留给读者一个梗/槽点。"
                    },
                    "emotional_tone": {
                        "base_tone": "快乐",
                        "emotional_intensity": "高，情绪感染力强。"
                    },
                    "writing_advice": "多用反转，多用自嘲。不要害怕冒犯（适度），怎么好玩怎么来，打破常规逻辑。"
                }
            },
            {
                "name": "文艺走心",
                "profile_data": {
                    "base_profile": {
                        "writing_style_summary": "情感细腻，修辞优美，适合心情记录、散文创作。",
                        "personal_tags": ["治愈", "情感", "唯美", "深夜"],
                        "radar_chart": {
                            "rationality": 20,
                            "humor": 20,
                            "rhetoric": 90,
                            "interactivity": 40,
                            "depth": 70
                        }
                    },
                    "language_style": {
                        "sentence_structure": "优美流畅，多排比，节奏感强，散文化。",
                        "vocabulary": "唯美，意象丰富（风、月、海、梦），书面语。",
                        "tone": "温柔、感性、细腻、略带忧伤或治愈。",
                        "rhetoric": "大量使用比喻、拟人、通感，注重画面感。"
                    },
                    "content_structure": {
                        "opening": "情景描写，营造氛围，或者一句触动人心的金句。",
                        "narrative_perspective": "第一人称，内心独白。",
                        "ending": "余音绕梁，引发共鸣，留白。"
                    },
                    "emotional_tone": {
                        "base_tone": "深情",
                        "emotional_intensity": "高，直击人心。"
                    },
                    "writing_advice": "注重细节描写，以情动人。多用感官描写（视觉、听觉、嗅觉），营造沉浸式体验。"
                }
            },
            {
                "name": "营销种草",
                "profile_data": {
                    "base_profile": {
                        "writing_style_summary": "热情洋溢，强调痛点和利益点，emoji丰富，适合产品推广。",
                        "personal_tags": ["种草", "安利", "好物", "小红书风"],
                        "radar_chart": {
                            "rationality": 40,
                            "humor": 50,
                            "rhetoric": 70,
                            "interactivity": 95,
                            "depth": 20
                        }
                    },
                    "language_style": {
                        "sentence_structure": "短句为主，感叹号多，重点突出。",
                        "vocabulary": "绝绝子、yyds、宝藏、必入、集美们。",
                        "tone": "热情、激动、闺蜜式分享。",
                        "rhetoric": "夸张，强调痛点和爽点，大量使用Emoji。"
                    },
                    "content_structure": {
                        "opening": "吸睛标题，痛点直击，或者直接展示效果。",
                        "narrative_perspective": "第一人称体验者。",
                        "ending": "强力推荐，引导关注/购买/收藏。"
                    },
                    "emotional_tone": {
                        "base_tone": "亢奋",
                        "emotional_intensity": "极高，充满煽动性。"
                    },
                    "writing_advice": "多用Emoji！情绪要饱满！重点词要加粗（或者加修饰）。把读者当成闺蜜来安利，强调“我”的真实体验。"
                }
            }
        ]

        # 3. Insert styles
        print("Inserting new styles...")
        for s in styles_data:
            style = StyleProfile(
                user_id=None, # Public style
                name=s["name"],
                profile_data=s["profile_data"]
            )
            db.add(style)
        
        db.commit()
        print("Successfully seeded 5 public styles.")

    except Exception as e:
        print(f"Error seeding styles: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_styles()
