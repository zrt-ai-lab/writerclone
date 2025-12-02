from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional
from fastapi import File, UploadFile
from sqlalchemy.orm import Session
from app.services.style_analyzer import analyze_style
from app.services.content_generator import generate_content, generate_content_stream, format_content_stream, refine_content_stream
from app.services.file_parser import parse_file
from app.api import auth
import json
import requests
from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.models.style import StyleProfile
from app.models.work import Work
from app.models.template import Template
from app.schemas.style import StyleCreate, StyleResponse, StyleUpdate
from app.schemas.template import TemplateCreate, TemplateUpdate, Template as TemplateSchema, FormatRequest, RefineRequest
from app.core.llm import call_llm
from sqlalchemy import or_

router = APIRouter()
router.include_router(auth.router, prefix="/auth", tags=["auth"])

@router.get("/ping")
def ping():
    return {"message": "pong"}

@router.get("/proxy-image")
async def proxy_image(url: str):
    try:
        # Simple proxy to bypass CORS
        resp = requests.get(url, stream=True, timeout=10)
        resp.raise_for_status()
        return StreamingResponse(
            resp.iter_content(chunk_size=8192), 
            media_type=resp.headers.get("content-type", "image/jpeg"),
            headers={"Access-Control-Allow-Origin": "*"}
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

class StyleAnalysisRequest(BaseModel):
    articles: List[str]

class BrainstormRequest(BaseModel):
    field: str # 'topic' or 'key_points'
    current_input: Optional[str] = None
    instruction: Optional[str] = None
    scene: str
    style_id: Optional[int] = None

class GenerationRequest(BaseModel):
    style_id: Optional[int] = None # Select a saved style
    style_profile: Optional[dict] = None # Or provide style data directly
    scene_type: str
    topic: str
    key_points: str
    mood: str = "normal"
    word_count: int = 200
    target_audience: str = "General"
    content_format: str = "Text"
    emoji_intensity: str = "auto"  # none, low, medium, high, auto
    use_images: bool = False
    media_config: Optional[dict] = None
    template_id: Optional[int] = None # Optional template for formatting

class WorkCreate(BaseModel):
    title: str
    content: str
    scene: str

class TemplateCreate(BaseModel):
    name: str
    description: Optional[str] = None
    scene: str
    structure: Optional[str] = None
    parameters: dict

class TemplateResponse(TemplateCreate):
    id: int
    user_id: Optional[int]
    
    class Config:
        from_attributes = True

@router.post("/parse-file")
async def parse_file_endpoint(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    text = await parse_file(file)
    return {"text": text}

@router.post("/analyze-style")
async def analyze_style_endpoint(
    request: StyleAnalysisRequest, 
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not request.articles:
        raise HTTPException(status_code=400, detail="No articles provided")
    
    style_profile_data = await analyze_style(request.articles)
    
    return style_profile_data

@router.post("/brainstorm")
async def brainstorm_endpoint(
    request: BrainstormRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # 1. Get Style Context
    style_context = ""
    if request.style_id:
        style = db.query(StyleProfile).filter(StyleProfile.id == request.style_id).first()
        if style:
            # Extract key style traits simply
            profile = style.profile_data
            style_context = f"风格特点: {json.dumps(profile.get('language_style', {}), ensure_ascii=False)}"

    # 2. Construct Prompt
    user_instruction = request.instruction or "请提供一些建议"
    
    if request.field == 'topic':
        prompt = f"""
你是一个创意助手。用户正在构思一个【{request.scene}】的写作主题。
当前已输入的内容: {request.current_input or "（无）"}
用户的具体要求/意图: {user_instruction}
{style_context}

请根据用户的要求，提供 1 个具体、吸引人的主题建议。
直接输出主题内容，不要包含任何前缀（如"建议主题："）或解释。
确保建议符合用户的意图。
"""
    elif request.field == 'key_points':
         prompt = f"""
你是一个写作助手。用户正在构思文章的核心要点。
场景: {request.scene}
当前已输入的内容(可能是主题或部分要点): {request.current_input or "（无）"}
用户的具体要求/意图: {user_instruction}
{style_context}

请根据用户的要求，构思一段核心要点或简要大纲。
直接输出内容，不要包含"建议要点："等前缀。
要点应具体、有逻辑，能够支撑起一篇完整的文章。可以使用列表形式（- 要点1\\n- 要点2）。
"""
    else:
        raise HTTPException(status_code=400, detail="Invalid field")

    # 3. Call LLM
    suggestion = await call_llm(prompt)
    
    # 4. Return
    return {"suggestion": suggestion.strip()}

# --- Style Management Endpoints ---

@router.get("/styles", response_model=List[StyleResponse])
def list_styles(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all style profiles for the current user + public styles"""
    styles = db.query(StyleProfile).filter(
        or_(StyleProfile.user_id == current_user.id, StyleProfile.user_id == None)
    ).order_by(StyleProfile.created_at.desc()).all()
    return styles

@router.post("/styles", response_model=StyleResponse)
def create_style(
    style_in: StyleCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Save a new style profile"""
    style = StyleProfile(
        user_id=current_user.id,
        name=style_in.name,
        profile_data=style_in.profile_data
    )
    db.add(style)
    db.commit()
    db.refresh(style)
    return style

@router.get("/styles/{style_id}", response_model=StyleResponse)
def get_style(
    style_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    style = db.query(StyleProfile).filter(StyleProfile.id == style_id, StyleProfile.user_id == current_user.id).first()
    if not style:
        raise HTTPException(status_code=404, detail="Style not found")
    return style

@router.delete("/styles/{style_id}")
def delete_style(
    style_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    style = db.query(StyleProfile).filter(StyleProfile.id == style_id, StyleProfile.user_id == current_user.id).first()
    if not style:
        raise HTTPException(status_code=404, detail="Style not found")
    
    db.delete(style)
    db.commit()
    return {"message": "Style deleted"}

@router.get("/style-profile")
def get_style_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db_profile = db.query(StyleProfile).filter(StyleProfile.user_id == current_user.id).order_by(StyleProfile.created_at.desc()).first()
    if not db_profile:
        raise HTTPException(status_code=404, detail="Style profile not found")
    return db_profile.profile_data.profile_data

@router.post("/generate")
async def generate_content_endpoint(
    request: GenerationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile_data = None
    if request.style_id:
        style = db.query(StyleProfile).filter(StyleProfile.id == request.style_id).first() # Allow public styles (no user_id check here for reading?)
        # Actually we should check permission? Public styles (user_id=None) are readable by anyone.
        # But user private styles should be checked.
        if style:
            if style.user_id and style.user_id != current_user.id:
                 raise HTTPException(status_code=403, detail="Not authorized to use this style")
            profile_data = style.profile_data
        else:
            raise HTTPException(status_code=404, detail="Selected style not found")
            
    if not profile_data and request.style_profile:
        profile_data = request.style_profile
        
    if not profile_data:
        # Fallback to public or user's latest
        db_profile = db.query(StyleProfile).filter(StyleProfile.user_id == current_user.id).order_by(StyleProfile.created_at.desc()).first()
        if db_profile:
            profile_data = db_profile.profile_data

    template_instruction = ""
    if request.template_id:
        template = db.query(Template).filter(Template.id == request.template_id).first()
        if template and template.structure:
            template_instruction = template.structure

    content = await generate_content(
        style_profile=profile_data,
        scene_type=request.scene_type,
        topic=request.topic,
        key_points=request.key_points,
        mood=request.mood,
        word_count=request.word_count,
        target_audience=request.target_audience,
        content_format=request.content_format,
        emoji_intensity=request.emoji_intensity,
        use_images=request.use_images,
        media_config=request.media_config,
        template_instruction=template_instruction
    )
    return content

@router.post("/generate-stream")
async def generate_content_stream_endpoint(
    request: GenerationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    print(f"DEBUG: Received content_format: {request.content_format}")
    profile_data = None
    if request.style_id:
        style = db.query(StyleProfile).filter(StyleProfile.id == request.style_id).first()
        if style:
            if style.user_id and style.user_id != current_user.id:
                 raise HTTPException(status_code=403, detail="Not authorized to use this style")
            profile_data = style.profile_data
        else:
            raise HTTPException(status_code=404, detail="Selected style not found")
            
    if not profile_data and request.style_profile:
        profile_data = request.style_profile
        
    if not profile_data:
        db_profile = db.query(StyleProfile).filter(StyleProfile.user_id == current_user.id).order_by(StyleProfile.created_at.desc()).first()
        if db_profile:
            profile_data = db_profile.profile_data

    template_instruction = ""
    if request.template_id:
        template = db.query(Template).filter(Template.id == request.template_id).first()
        if template and template.structure:
            template_instruction = template.structure

    async def event_generator():
        async for chunk in generate_content_stream(
            style_profile=profile_data,
            scene_type=request.scene_type,
            topic=request.topic,
            key_points=request.key_points,
            mood=request.mood,
            word_count=request.word_count,
            target_audience=request.target_audience,
            content_format=request.content_format,
            emoji_intensity=request.emoji_intensity,
            use_images=request.use_images,
            media_config=request.media_config,
            template_instruction=template_instruction
        ):
            yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
            
    return StreamingResponse(event_generator(), media_type="text/event-stream")

@router.post("/works")
def save_work(
    work_in: WorkCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    work = Work(
        user_id=current_user.id,
        title=work_in.title,
        content=work_in.content,
        scene=work_in.scene
    )
    db.add(work)
    db.commit()
    db.refresh(work)
    return {"id": work.id, "message": "Work saved successfully"}

@router.get("/works")
def list_works(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    works = db.query(Work).filter(Work.user_id == current_user.id).order_by(Work.created_at.desc()).all()
    return works

@router.delete("/works/{work_id}")
def delete_work(
    work_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    work = db.query(Work).filter(Work.id == work_id, Work.user_id == current_user.id).first()
    if not work:
        raise HTTPException(status_code=404, detail="Work not found")
    
    db.delete(work)
    db.commit()
    return {"message": "Work deleted"}

@router.put("/works/{work_id}")
def update_work(
    work_id: int,
    work_in: WorkCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    work = db.query(Work).filter(Work.id == work_id, Work.user_id == current_user.id).first()
    if not work:
        raise HTTPException(status_code=404, detail="Work not found")
    
    work.title = work_in.title
    work.content = work_in.content
    work.scene = work_in.scene
    db.commit()
    db.refresh(work)
    return work

@router.get("/templates", response_model=List[TemplateResponse])
def list_templates(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    templates = db.query(Template).filter(
        or_(Template.user_id == None, Template.user_id == current_user.id)
    ).all()
    return templates

@router.post("/templates", response_model=TemplateResponse)
def create_template(
    template_in: TemplateCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    template = Template(
        user_id=current_user.id,
        name=template_in.name,
        description=template_in.description,
        scene=template_in.scene,
        structure=template_in.structure,
        parameters=template_in.parameters
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    return template

@router.delete("/templates/{template_id}")
def delete_template(
    template_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    template = db.query(Template).filter(Template.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    # Check permission: can only delete own templates
    if template.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete system templates or other users' templates")
    
    db.delete(template)
    db.commit()
    return {"message": "Template deleted"}

@router.put("/templates/{template_id}", response_model=TemplateResponse)
def update_template(
    template_id: int,
    template_in: TemplateUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    template = db.query(Template).filter(Template.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    if template.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update")
    
    if template_in.name is not None:
        template.name = template_in.name
    if template_in.scene is not None:
        template.scene = template_in.scene
    if template_in.description is not None:
        template.description = template_in.description
    if template_in.structure is not None:
        template.structure = template_in.structure
    if template_in.parameters is not None:
        template.parameters = template_in.parameters
        
    db.commit()
    db.refresh(template)
    return template

@router.post("/format")
async def ai_format_content(
    request: FormatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    instruction = ""
    
    if request.template_id:
        template = db.query(Template).filter(Template.id == request.template_id).first()
        if not template:
            raise HTTPException(status_code=404, detail="Template not found")
        if template.structure:
            instruction = template.structure
    elif request.custom_instruction:
        instruction = request.custom_instruction
    
    if not instruction:
        instruction = "请优化这段内容的排版，使其更易读，分段清晰，重点突出。"
        
    prompt = f"""
Role: 专业排版助手
Task: 根据以下【排版要求】重写【原文内容】。
Requirements:
1. 保持原文的核心意思和语气不变。
2. 仅调整格式、分段、标点、列表等视觉结构。
3. 如果【排版要求】中有特定的结构（如"标题+正文+金句"），请严格遵循。

【排版要求】
{instruction}

【原文内容】
{request.content}

请直接输出排版后的内容：
"""
    
    formatted_content = await call_llm(prompt=prompt)
    return {"formatted_content": formatted_content}

@router.post("/format-stream")
async def ai_format_content_stream(
    request: FormatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    instruction = ""
    
    if request.template_id:
        template = db.query(Template).filter(Template.id == request.template_id).first()
        if not template:
            raise HTTPException(status_code=404, detail="Template not found")
        if template.structure:
            instruction = template.structure
    elif request.custom_instruction:
        instruction = request.custom_instruction
    
    if not instruction:
        instruction = "请优化这段内容的排版，使其更易读，分段清晰，重点突出。"
        
    async def event_generator():
        async for chunk in format_content_stream(
            content=request.content,
            instruction=instruction
        ):
            yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
            
    return StreamingResponse(event_generator(), media_type="text/event-stream")

@router.post("/refine-stream")
async def ai_refine_content_stream(
    request: RefineRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile_data = None
    if request.style_id:
        style = db.query(StyleProfile).filter(StyleProfile.id == request.style_id, StyleProfile.user_id == current_user.id).first()
        if style:
            profile_data = style.profile_data
        else:
            pass
            
    if not profile_data and request.style_profile:
        profile_data = request.style_profile
        
    if not profile_data:
        db_profile = db.query(StyleProfile).filter(StyleProfile.user_id == current_user.id).order_by(StyleProfile.created_at.desc()).first()
        if db_profile:
            profile_data = db_profile.profile_data
    
    if not profile_data:
        profile_data = {}

    async def event_generator():
        async for chunk in refine_content_stream(
            content=request.content,
            instruction=request.instruction,
            style_profile=profile_data
        ):
            yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
            
    return StreamingResponse(event_generator(), media_type="text/event-stream")
