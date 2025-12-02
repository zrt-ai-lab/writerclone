from app.core.database import SessionLocal, engine, Base
from app.models.template import Template
from app.models.user import User
from app.models.style import StyleProfile
from app.models.work import Work

def seed_templates():
    # Ensure tables exist
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    # Define system templates
    templates_data = [
        {
            "name": "朋友圈-日常分享",
            "scene": "朋友圈",
            "description": "轻松分享日常生活瞬间，记录美好时刻。",
            "structure": "1. 场景描述（今天去了哪里，干了什么）\n2. 个人感受（心情如何，有什么感悟）\n3. 互动/金句（结尾升华，或问大家怎么看）",
            "parameters": {"mood": "energetic", "length": "short", "format": "纯文本", "emoji": "medium"}
        },
        {
            "name": "公众号-深度观点",
            "scene": "公众号",
            "description": "针对热点或行业话题发表深度见解，建立专业形象。",
            "structure": "1. 引入话题（引用热点事件或常见现象）\n2. 核心观点（直接亮出态度）\n3. 论据支撑（分三点阐述，数据+案例）\n4. 总结升华（对未来的展望或行动建议）",
            "parameters": {"mood": "professional", "length": "medium", "format": "Markdown", "emoji": "low"}
        },
        {
            "name": "小红书-好物种草",
            "scene": "小红书",
            "description": "推荐值得买的好东西，吸引粉丝关注。",
            "structure": "1. 吸引眼球的标题（痛点+解决方案+表情包）\n2. 痛点/场景（你是否也遇到过...）\n3. 产品亮点（核心卖点介绍）\n4. 体验感受（真实使用心得）\n5. 购买建议 + 标签（#好物推荐 #种草）",
            "parameters": {"mood": "recommendation", "length": "short", "format": "纯文本", "emoji": "high"}
        },
        {
            "name": "工作周报",
            "scene": "工作汇报",
            "description": "总结本周工作成果与下周计划，汇报工作进度。",
            "structure": "1. 本周重点工作（列出完成的Top3任务）\n2. 详细进展/数据（用数据说话，展示成果）\n3. 遇到的问题（需要协调的资源或风险）\n4. 下周计划（明确目标和时间点）",
            "parameters": {"mood": "professional", "length": "medium", "format": "纯文本", "emoji": "none"}
        }
    ]

    try:
        print("Checking for system templates...")
        for data in templates_data:
            existing = db.query(Template).filter(Template.name == data["name"], Template.user_id == None).first()
            if not existing:
                print(f"Creating template: {data['name']}")
                template = Template(
                    user_id=None, # System template
                    name=data["name"],
                    scene=data["scene"],
                    description=data["description"],
                    structure=data["structure"],
                    parameters=data["parameters"]
                )
                db.add(template)
            else:
                # Skip update if exists to avoid overwriting potential changes or redundant ops
                pass 
        
        db.commit()
        print("Templates check completed.")
    except Exception as e:
        print(f"Error seeding templates: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_templates()
