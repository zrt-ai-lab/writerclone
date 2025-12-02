from app.core.llm import call_llm, call_llm_stream
from app.core.prompts import CONTENT_GENERATION_PROMPT, FORMAT_PROMPT
from app.services.media_generator import generate_image, generate_video, generate_image_stream
from typing import AsyncGenerator
import json
import re
import logging
import asyncio

logger = logging.getLogger(__name__)

async def generate_content(style_profile: dict, scene_type: str, topic: str, key_points: str, mood: str, word_count: int, target_audience: str = "General", content_format: str = "Text", emoji_intensity: str = "auto", use_images: bool = False, media_config: dict = None, template_instruction: str = "") -> dict:
    """
    Generate content using LLM based on style profile.
    """
    
    # Backwards compatibility for use_images parameter
    if media_config is None:
        media_config = {"images": use_images, "video": False}
    
    # Construct media instruction
    media_markers = []
    if media_config.get("images"):
        media_markers.append("images")
    if media_config.get("video"):
        media_markers.append("video")
        
    if not media_markers:
        media_instruction = "【严禁多媒体建议】本次生成不需要任何 AI 绘画或视频提示词，请勿生成 [MEDIA_PROMPT_...] 或任何类似内容，只需输出正文即可。"
    else:
        media_instruction = "【需要多媒体生成建议】\n"
        
        if media_config.get("images"):
            # Fix parameter extraction to match frontend payload
            img_opts = media_config.get("image_options", {})
            img_n = int(img_opts.get("count", 1))
            img_style = img_opts.get("style", "High quality, realistic style")
            
            if img_n > 1:
                media_instruction += f"1. 请在正文中你认为最适合插入配图的地方，插入 {img_n} 个 `[IMG]` 标记（每个标记代表一张插图）。\n"
                media_instruction += f"2. 在文末（正文结束后），额外附上 {img_n} 个适合本文不同段落的 AI 生成提示词（JSON 数组格式）。请确保每个提示词都与文章内容紧密相关且彼此不同。\n"
                media_instruction += f"   格式要求：\n---\n[MEDIA_PROMPT_IMAGE_LIST]: [\"{img_style}, 第一张图片的详细中文描述...\", \"{img_style}, 第二张图片的详细中文描述...\"]\n"
            else:
                media_instruction += f"1. 请在正文中你认为最适合插入配图的地方，插入 1 个 `[IMG]` 标记。\n"
                media_instruction += f"2. 在文末（正文结束后），额外附上适合本文的 AI 生成提示词（Prompt，中文）。\n"
                media_instruction += f"   格式要求：\n---\n[MEDIA_PROMPT_IMAGE]: {img_style}, 图片的详细中文描述...\n"
            
        if media_config.get("video"):
            media_instruction += "3. 如果生成视频，请在文末附上视频提示词。\n"
            media_instruction += "   格式要求：\n---\n[MEDIA_PROMPT_VIDEO]: 电影质感, 动态画面, 视频场景的详细中文描述...\n"
            
        media_instruction += "---\n"

    # Convert emoji_intensity code to verbose instruction
    emoji_instruction_map = {
        "none": "【严禁使用 Emoji】全文不得出现任何 Emoji 表情。",
        "low": "【少量使用 Emoji】全文仅在关键处使用 1-3 个 Emoji，保持克制。",
        "medium": "【适量使用 Emoji】每段话结尾或情感强烈处可以使用 1 个 Emoji，作为点缀。",
        "high": "【大量使用 Emoji】每句话或每行都可以包含 Emoji，营造活泼、热烈的氛围，类似小红书风格。",
        "auto": "【自动判断】根据 User Style Profile 中的习惯决定是否使用。"
    }
    
    emoji_instruction = emoji_instruction_map.get(emoji_intensity, "根据用户风格自动决定")

    # Enhance instruction for 'Communication Script'
    if scene_type == "沟通话术":
        script_instruction = """
        【话术场景特殊要求】：
        1. 请采用“对话脚本”或“场景模拟”的形式。
        2. 清晰标注角色（如：【我】vs【客户】/【对方】）。
        3. 如果适用，提供“高情商回复”和“普通回复”的对比，或者“应对策略A/B”。
        4. 语气要自然口语化，符合实际沟通场景。
        """
        template_instruction = (template_instruction or "") + script_instruction

    # Prepare dynamic image instruction for HTML formats
    html_image_instruction = ""
    if media_config.get("images"):
        img_n = int(media_config.get("image_options", {}).get("count", 1))
        html_image_instruction = f"""
        5. 图片适配：
           - 必须包含 CSS 类 `.card-image` 用于包裹图片：
             `.card-image {{ width: 100%; margin: 15px 0; border-radius: 8px; overflow: hidden; }}`
             `.card-image img {{ width: 100%; height: auto; display: block; }}`
           - 请根据生图数量（{img_n}张），在正文合适位置均匀插入 {img_n} 个 `<div class="card-image"><div class="ai-image-placeholder"></div></div>` 作为配图占位。
           - 严禁直接插入裸露的 `<img>` 标签。
        """
    else:
        html_image_instruction = """
        5. 图片适配：本次不需要配图，请不要在 HTML 中预留任何图片位置或插入 img 标签。
        """

    # Enhance HTML format instruction
    if content_format == "HTML":
        content_format = f"""HTML
        【排版设计强制要求】：
        1. 输出内容必须是纯 HTML 源代码，不要使用 Markdown 的 ```html``` 代码块包裹。
        2. 必须包含内联 CSS 样式（Inline Styles）或 <style> 块，确保页面美观、现代。
        3. 设计风格：根据情绪基调“{mood}”进行配色和排版。
        4. 版式要求：
           - 移动端优先（Responsive），主体容器宽度控制在 650px 以内，居中显示。
           - 使用卡片式设计，有轻微的阴影（box-shadow）和圆角（border-radius: 12px）。
           - 正文字体大小 16px-18px，颜色 #333，行高 1.8，段落间距 1.5em。
           - 标题要有设计感（例如：左侧装饰线、底部渐变边框等）。
           - 背景色：根据情调选择（如米色、淡蓝、极简灰等），不要纯白死板。
        {html_image_instruction}
        """
    elif content_format == "小红书卡片":
        content_format = f"""HTML
        【小红书卡片设计强制要求】：
        1. 输出内容必须是纯 HTML 源代码，不要使用 Markdown 的 ```html``` 代码块包裹。
        2. 必须包含内联 CSS 样式。
        3. 设计风格：小红书 Ins 风，高饱和度配色，圆角卡片（border-radius: 16px）。
        4. 版式要求：
           - 模拟手机屏幕宽度（375px），居中显示。
           - 使用卡片容器，背景色偏暖（如浅粉、米白）。
           - 标题要大，使用 Emoji 装饰。
           - 正文短句为主，标签化。
           - 底部模拟互动栏（点赞、收藏图标）。
        {html_image_instruction}
        """
    elif content_format == "知识卡片":
        content_format = f"""HTML
        【知识卡片设计强制要求】：
        1. 输出内容必须是纯 HTML 源代码，不要使用 Markdown 的 ```html``` 代码块包裹。
        2. 必须包含内联 CSS 样式。
        3. 设计风格：极简、高冷、Notion 风格或 Obsidian 风格。
        4. 版式要求：
           - 宽度固定（400px），居中显示，适合截图分享。
           - 背景色：纯白或深色模式（根据心情“{mood}”决定）。
           - 边框：细线条，阴影柔和。
           - 核心观点必须高亮（Highlight，使用背景色块）。
           - 底部附上“金句”或“总结”。
        {html_image_instruction}
        """
    elif content_format == "Markdown":
        content_format = """Markdown
        【Markdown 格式要求】：
        1. 必须严格使用 Markdown 语法。
        2. 标题使用 #, ##, ###。
        3. 列表使用 - 或 1.。
        4. 引用使用 >。
        5. 强调使用 **粗体**。
        """

    # Enforce strict word count instruction
    word_count_instruction = f"{word_count}字左右（严格控制，偏差不超过10%）"

    # Use replace chain to avoid potential KeyError if prompt contains braces
    prompt = CONTENT_GENERATION_PROMPT.replace(
        "{style_profile}", json.dumps(style_profile, ensure_ascii=False)
    ).replace(
        "{scene_type}", scene_type
    ).replace(
        "{topic}", topic
    ).replace(
        "{key_points}", key_points
    ).replace(
        "{mood}", mood
    ).replace(
        "{word_count}", word_count_instruction
    ).replace(
        "{topic}", topic
    ).replace(
        "{key_points}", key_points
    ).replace(
        "{mood}", mood
    ).replace(
        "{content_format}", content_format
    ).replace(
        "{emoji_instruction}", emoji_instruction
    ).replace(
        "{media_instruction}", media_instruction
    ).replace(
        "{template_instruction}", template_instruction or "无特殊排版要求，请保持清晰易读。"
    )
    
    response_text = await call_llm(
        prompt=prompt,
        system_prompt="You are a professional AI writing assistant. You must strictly imitate the user's style."
    )
    
    # Process Media Generation
    final_content = response_text
    media_append = ""
    
    # Helper to strip prompts from content
    def strip_prompt_block(content, marker):
        pattern = re.compile(f"---+\s*{re.escape(marker)}.*?(?:---|$)", re.DOTALL)
        # Also match without --- prefix just in case
        pattern2 = re.compile(f"{re.escape(marker)}.*?(?:---|$)", re.DOTALL)
        
        content = pattern.sub("", content)
        content = pattern2.sub("", content)
        return content

    if media_config.get("images"):
        prompts_to_generate = []
        is_list = False
        
        # 1. Try to extract prompt LIST
        # Improved parser: find start marker, then count brackets to extract valid JSON array
        start_marker = "[MEDIA_PROMPT_IMAGE_LIST]:"
        s_idx = response_text.find(start_marker)
        
        if s_idx != -1:
            try:
                content_after = response_text[s_idx + len(start_marker):]
                # Find first '['
                json_start = content_after.find('[')
                if json_start != -1:
                    # Count brackets to find the matching closing ']'
                    bracket_count = 0
                    json_end = -1
                    for i, char in enumerate(content_after[json_start:]):
                        if char == '[':
                            bracket_count += 1
                        elif char == ']':
                            bracket_count -= 1
                            if bracket_count == 0:
                                json_end = json_start + i + 1
                                break
                    
                    if json_end != -1:
                        json_str = content_after[json_start:json_end]
                        prompts_to_generate = json.loads(json_str)
                        logger.info(f"Found Image Prompt List: {prompts_to_generate}")
                        final_content = strip_prompt_block(final_content, "[MEDIA_PROMPT_IMAGE_LIST]")
                        is_list = True
            except Exception as e:
                logger.error(f"Failed to parse image prompt list: {e}")
        
        # 2. If no list, try to extract SINGLE prompt
        if not prompts_to_generate:
            img_match = re.search(r"\[MEDIA_PROMPT_IMAGE\]:\s*(.*?)(?:\n|\[|---|$)", response_text, re.DOTALL)
            if img_match:
                single_prompt = img_match.group(1).strip()
                prompts_to_generate = [single_prompt]
                logger.info(f"Found Single Image Prompt: {single_prompt}")
                final_content = strip_prompt_block(final_content, "[MEDIA_PROMPT_IMAGE]")
        
        if prompts_to_generate:
            # Generate Images
            img_opts = media_config.get("image_options", {})
            img_size = img_opts.get("size", "1024x1024")
            img_n = int(img_opts.get("count", 1))
            
            # If we have a list of distinct prompts, pass the list directly
            # If we have a single prompt but N > 1 (and it wasn't parsed as a list), 
            # we pass the single string and let generate_image handle N variations.
            
            img_urls = []
            if is_list:
                # prompts_to_generate is a list of strings
                img_urls = await generate_image(prompts_to_generate, size=img_size)
            else:
                # prompts_to_generate has 1 string, but we might want N variations if N > 1
                img_urls = await generate_image(prompts_to_generate[0], n=img_n, size=img_size)
            
            # Insert images into content where [IMG] markers are
            if img_urls:
                # Need to match URLs to Prompts for alt text
                # If is_list, len(img_urls) should roughly match len(prompts_to_generate)
                # But async gathering order is preserved, so we can zip safely
                
                for i, url in enumerate(img_urls):
                    # Determine alt text
                    if is_list and i < len(prompts_to_generate):
                        alt_text = prompts_to_generate[i]
                    else:
                        alt_text = prompts_to_generate[0] if prompts_to_generate else "Generated Image"
                        
                    # Replace first occurrence of [IMG]
                    is_html_mode = content_format.startswith("HTML") or content_format in ["小红书卡片", "知识卡片"]
                    if is_html_mode:
                        img_tag = f'\n<img src="{url}" alt="{alt_text}" style="max-width:100%; height:auto; border-radius: 8px; display:block; margin: 20px auto;">\n'
                        if "[IMG]" in final_content:
                            final_content = final_content.replace("[IMG]", img_tag, 1)
                        else:
                            # Try to insert inside body using regex (case insensitive)
                            body_match = re.search(r"</body>", final_content, re.IGNORECASE)
                            if body_match:
                                final_content = re.sub(r"</body>", f"{img_tag}\n</body>", final_content, count=1, flags=re.IGNORECASE)
                            else:
                                # Append with a wrapper to ensure it doesn't overflow if outside main container
                                media_append += f'\n<div style="width:100%; max-width:100%; margin:0 auto;">{img_tag}</div>'
                    else:
                        if "[IMG]" in final_content:
                            final_content = final_content.replace("[IMG]", f"\n![{alt_text}]({url})\n", 1)
                        else:
                            # Append remaining
                            media_append += f"\n\n![{alt_text}]({url})"

    if media_config.get("video"):
        # Extract video prompt
        vid_match = re.search(r"\[MEDIA_PROMPT_VIDEO\]:\s*(.*?)(?:\n|\[|---|$)", response_text, re.DOTALL)
        if vid_match:
            vid_prompt = vid_match.group(1).strip()
            logger.info(f"Found Video Prompt: {vid_prompt}")
            
            # Remove the prompt block from final content
            final_content = strip_prompt_block(final_content, "[MEDIA_PROMPT_VIDEO]")
            
            # Generate Video
            vid_opts = media_config.get("video_options", {})
            vid_duration = int(vid_opts.get("duration", 5))
            # Frontend sends 'aspect_ratio', ensuring compatibility
            vid_ratio = vid_opts.get("aspect_ratio", "16:9")
            
            vid_url = await generate_video(vid_prompt, duration=vid_duration, ratio=vid_ratio)
            if vid_url:
                media_append += f"\n\n<video controls width='100%' src='{vid_url}'></video>"

    # Clean up trailing separators
    final_content = re.sub(r"---+\s*$", "", final_content.strip())
    
    # Append media
    final_content += media_append
    
    # 直接返回 Markdown 内容
    return {
        "versions": [
            {
                "name": "生成结果",
                "content": final_content
            }
        ]
    }

async def generate_content_stream(style_profile: dict, scene_type: str, topic: str, key_points: str, mood: str, word_count: int, target_audience: str = "General", content_format: str = "Text", emoji_intensity: str = "auto", use_images: bool = False, media_config: dict = None, template_instruction: str = "") -> AsyncGenerator[dict, None]:
    """
    Generate content using LLM based on style profile (Streaming).
    Yields chunks: {"type": "text", "content": "..."} or {"type": "media", ...}
    """
    logger.info(f"Generate Stream media_config: {media_config}")
    
    if media_config is None:
        media_config = {"images": use_images, "video": False}
    
    media_markers = []
    if media_config.get("images"):
        media_markers.append("images")
    if media_config.get("video"):
        media_markers.append("video")
        
    if not media_markers:
        media_instruction = "【严禁多媒体建议】本次生成不需要任何 AI 绘画或视频提示词，请勿生成 [MEDIA_PROMPT_...] 或任何类似内容，只需输出正文即可。"
    else:
        media_instruction = "【需要多媒体生成建议】\n"
        if media_config.get("images"):
            img_opts = media_config.get("image_options", {})
            img_n = int(img_opts.get("count", 1))
            img_style = img_opts.get("style", "High quality, realistic style")
            
            if img_n > 1:
                media_instruction += f"1. 请在正文中你认为最适合插入配图的地方，插入 {img_n} 个 `[IMG]` 标记（每个标记代表一张插图）。\n"
                media_instruction += f"2. 在文末（正文结束后），额外附上 {img_n} 个适合本文不同段落的 AI 生成提示词（JSON 数组格式）。请确保每个提示词都与文章内容紧密相关且彼此不同。\n"
                media_instruction += f"   格式要求：\n---\n[MEDIA_PROMPT_IMAGE_LIST]: [\"{img_style}, 第一张图片的详细中文描述...\", \"{img_style}, 第二张图片的详细中文描述...\"]\n"
            else:
                media_instruction += f"1. 请在正文中你认为最适合插入配图的地方，插入 1 个 `[IMG]` 标记。\n"
                media_instruction += f"2. 在文末（正文结束后），额外附上适合本文的 AI 生成提示词（Prompt，中文）。\n"
                media_instruction += f"   格式要求：\n---\n[MEDIA_PROMPT_IMAGE]: {img_style}, 图片的详细中文描述...\n"
            
        if media_config.get("video"):
            media_instruction += "3. 【重要】你必须在文末附上视频生成提示词，不可省略。\n"
            media_instruction += "   格式要求：\n---\n[MEDIA_PROMPT_VIDEO]: 电影质感, 动态画面, 视频场景的详细中文描述...\n"
            
        media_instruction += "---\n"

    emoji_instruction_map = {
        "none": "【严禁使用 Emoji】全文不得出现任何 Emoji 表情。",
        "low": "【少量使用 Emoji】全文仅在关键处使用 1-3 个 Emoji，保持克制。",
        "medium": "【适量使用 Emoji】每段话结尾或情感强烈处可以使用 1 个 Emoji，作为点缀。",
        "high": "【大量使用 Emoji】每句话或每行都可以包含 Emoji，营造活泼、热烈的氛围，类似小红书风格。",
        "auto": "【自动判断】根据 User Style Profile 中的习惯决定是否使用。"
    }
    emoji_instruction = emoji_instruction_map.get(emoji_intensity, "根据用户风格自动决定")

    if scene_type == "沟通话术":
        script_instruction = """
        【话术场景特殊要求】：
        1. 请采用“对话脚本”或“场景模拟”的形式。
        2. 清晰标注角色（如：【我】vs【客户】/【对方】）。
        3. 如果适用，提供“高情商回复”和“普通回复”的对比，或者“应对策略A/B”。
        4. 语气要自然口语化，符合实际沟通场景。
        """
        template_instruction = (template_instruction or "") + script_instruction

    # Prepare dynamic image instruction for HTML formats
    html_image_instruction = ""
    if media_config.get("images"):
        img_n = int(media_config.get("image_options", {}).get("count", 1))
        html_image_instruction = f"""
        5. 图片适配：
           - 必须包含 CSS 类 `.card-image` 用于包裹图片：
             `.card-image {{ width: 100%; margin: 15px 0; border-radius: 8px; overflow: hidden; }}`
             `.card-image img {{ width: 100%; height: auto; display: block; }}`
           - 请根据生图数量（{img_n}张），在正文合适位置均匀插入 {img_n} 个 `<div class="card-image"><div class="ai-image-placeholder"></div></div>` 作为配图占位。
           - 严禁直接插入裸露的 `<img>` 标签。
        """
    else:
        html_image_instruction = """
        5. 图片适配：本次不需要配图，请不要在 HTML 中预留任何图片位置或插入 img 标签。
        """

    if content_format == "HTML":
        content_format = f"""HTML
        【排版设计强制要求】：
        1. 输出内容必须是纯 HTML 源代码，不要使用 Markdown 的 ```html``` 代码块包裹。
        2. 必须包含内联 CSS 样式（Inline Styles）或 <style> 块，确保页面美观、现代。
        3. 设计风格：根据情绪基调“{mood}”进行配色和排版。
        4. 版式要求：
           - 移动端优先（Responsive），主体容器宽度控制在 650px 以内，居中显示。
           - 使用卡片式设计，有轻微的阴影（box-shadow）和圆角（border-radius: 12px）。
           - 正文字体大小 16px-18px，颜色 #333，行高 1.8，段落间距 1.5em。
           - 标题要有设计感。
           - 背景色：根据情调选择（如米色、淡蓝、极简灰等）。
        {html_image_instruction}
        """
    elif content_format == "小红书卡片":
        content_format = f"""HTML
        【小红书卡片设计强制要求】：
        1. 输出内容必须是纯 HTML 源代码，不要使用 Markdown 的 ```html``` 代码块包裹。
        2. 必须包含内联 CSS 样式。
        3. 设计风格：小红书 Ins 风，高饱和度配色，圆角卡片（border-radius: 16px）。
        4. 版式要求：
           - 模拟手机屏幕宽度（375px），居中显示。
           - 使用卡片容器，背景色偏暖（如浅粉、米白）。
           - 标题要大，使用 Emoji 装饰。
           - 正文短句为主，标签化。
           - 底部模拟互动栏（点赞、收藏图标）。
        {html_image_instruction}
        """
    elif content_format == "知识卡片":
        content_format = f"""HTML
        【知识卡片设计强制要求】：
        1. 输出内容必须是纯 HTML 源代码，不要使用 Markdown 的 ```html``` 代码块包裹。
        2. 必须包含内联 CSS 样式。
        3. 设计风格：极简、高冷、Notion 风格或 Obsidian 风格。
        4. 版式要求：
           - 宽度固定（400px），居中显示，适合截图分享。
           - 背景色：纯白或深色模式（根据心情“{mood}”决定）。
           - 边框：细线条，阴影柔和。
           - 核心观点必须高亮（Highlight，使用背景色块）。
           - 底部附上“金句”或“总结”。
        {html_image_instruction}
        """

    prompt = CONTENT_GENERATION_PROMPT.replace(
        "{style_profile}", json.dumps(style_profile, ensure_ascii=False)
    ).replace(
        "{scene_type}", scene_type
    ).replace(
        "{topic}", topic
    ).replace(
        "{key_points}", key_points
    ).replace(
        "{mood}", mood
    ).replace(
        "{word_count}", str(word_count)
    ).replace(
        "{target_audience}", target_audience
    ).replace(
        "{content_format}", content_format
    ).replace(
        "{emoji_instruction}", emoji_instruction
    ).replace(
        "{media_instruction}", media_instruction
    ).replace(
        "{template_instruction}", template_instruction or "无特殊排版要求，请保持清晰易读。"
    )
    
    full_response = ""
    yielded_len = 0
    STOP_MARKER = "[MEDIA_PROMPT"
    BUFFER_SIZE = 20
    
    async for chunk in call_llm_stream(
        prompt=prompt,
        system_prompt="You are a professional AI writing assistant. You must strictly imitate the user's style."
    ):
        full_response += chunk
        
        if STOP_MARKER in full_response:
            continue
            
        safe_len = len(full_response) - BUFFER_SIZE
        if safe_len > yielded_len:
            to_yield = full_response[yielded_len:safe_len]
            yield {"type": "text", "content": to_yield}
            yielded_len += len(to_yield)

    marker_idx = full_response.find(STOP_MARKER)
    
    if marker_idx != -1:
        cutoff = marker_idx
        prev_context = full_response[max(0, marker_idx-10):marker_idx]
        if "---\n" in prev_context:
            sep_idx = prev_context.rfind("---\n")
            context_start_in_full = max(0, marker_idx-10)
            absolute_sep_idx = context_start_in_full + sep_idx
            if absolute_sep_idx > 0 and full_response[absolute_sep_idx-1] == '\n':
                cutoff = absolute_sep_idx - 1
            else:
                cutoff = absolute_sep_idx
        
        if cutoff > yielded_len:
            yield {"type": "text", "content": full_response[yielded_len:cutoff]}
            yielded_len = cutoff
    else:
        if len(full_response) > yielded_len:
            yield {"type": "text", "content": full_response[yielded_len:]}
    
    # Media handling
    def strip_prompt_block(content, marker):
        pattern = re.compile(f"---+\s*{re.escape(marker)}.*?(?:---|$)", re.DOTALL)
        pattern2 = re.compile(f"{re.escape(marker)}.*?(?:---|$)", re.DOTALL)
        content = pattern.sub("", content)
        content = pattern2.sub("", content)
        return content

    if media_config.get("images"):
        prompts_to_generate = []
        is_list = False
        
        start_marker = "[MEDIA_PROMPT_IMAGE_LIST]:"
        s_idx = full_response.find(start_marker)
        
        if s_idx != -1:
            try:
                content_after = full_response[s_idx + len(start_marker):]
                json_start = content_after.find('[')
                if json_start != -1:
                    bracket_count = 0
                    json_end = -1
                    for i, char in enumerate(content_after[json_start:]):
                        if char == '[':
                            bracket_count += 1
                        elif char == ']':
                            bracket_count -= 1
                            if bracket_count == 0:
                                json_end = json_start + i + 1
                                break
                    
                    if json_end != -1:
                        json_str = content_after[json_start:json_end]
                        prompts_to_generate = json.loads(json_str)
                        logger.info(f"Found Image Prompt List: {prompts_to_generate}")
                        is_list = True
            except Exception as e:
                logger.error(f"Failed to parse image prompt list: {e}")
        
        if not prompts_to_generate:
            img_match = re.search(r"\[MEDIA_PROMPT_IMAGE\]:\s*(.*?)(?:\n|\[|---|$)", full_response, re.DOTALL)
            if img_match:
                single_prompt = img_match.group(1).strip()
                prompts_to_generate = [single_prompt]
                logger.info(f"Found Single Image Prompt: {single_prompt}")

        if prompts_to_generate:
            visible_content = full_response[:yielded_len]
            
            # Check if placeholder exists
            placeholder_check = "ai-image-placeholder" in visible_content or "[IMG]" in visible_content
            
            if not placeholder_check:
                logger.info("Missing placeholder in output, injecting them...")
                is_html_mode = content_format.startswith("HTML") or "卡片" in content_format
                injected_content = visible_content
                
                if is_html_mode:
                    # Inject multiple placeholders if needed
                    num_needed = len(prompts_to_generate) if is_list else int(media_config.get("image_options", {}).get("count", 1))
                    count = 0
                    
                    placeholder_html = "\n<div class='card-image'><div class='ai-image-placeholder'></div></div>"
                    
                    # Strategy 1: Inject after paragraphs (</p>)
                    def p_replacer(match):
                        nonlocal count
                        if count < num_needed:
                            count += 1
                            return f"{match.group(1)}{placeholder_html}"
                        return match.group(0)
                        
                    injected_content = re.sub(r"(</p>)", p_replacer, injected_content, flags=re.IGNORECASE)
                    
                    # Strategy 2: Inject after line breaks (<br>)
                    if count < num_needed:
                         def br_replacer(match):
                            nonlocal count
                            if count < num_needed:
                                count += 1
                                return f"{match.group(1)}{placeholder_html}"
                            return match.group(0)
                         injected_content = re.sub(r"(<br\s*/?>)", br_replacer, injected_content, flags=re.IGNORECASE)

                    # Strategy 3: If still needed, append to card-body or body
                    if count < num_needed:
                        remaining = num_needed - count
                        extras = (placeholder_html * remaining)
                        
                        card_match = re.search(r"(<div[^>]*class=['\"].*?card.*?[^>]*>)", injected_content, re.IGNORECASE)
                        body_match = re.search(r"(<body[^>]*>)", injected_content, re.IGNORECASE)
                        
                        if card_match:
                            # Inject at start of card
                            injected_content = injected_content.replace(card_match.group(1), f"{card_match.group(1)}{extras}", 1)
                        elif body_match:
                            injected_content = injected_content.replace(body_match.group(1), f"{body_match.group(1)}{extras}", 1)
                        elif "</body>" in injected_content:
                             injected_content = injected_content.replace("</body>", f"{extras}\n</body>")
                        else:
                             injected_content += extras
                else:
                    # Markdown
                    injected_content += "\n\n[IMG]" * (len(prompts_to_generate) if is_list else 1)
                
                yield {"type": "replace_full", "content": injected_content}
            
            yield {"type": "status", "message": "🎨 正在绘制配图..."}
            await asyncio.sleep(0.01)
            
            try:
                img_opts = media_config.get("image_options", {})
                img_size = img_opts.get("size", "1024x1024")
                img_n = int(img_opts.get("count", 1))
                
                img_generator = None
                if is_list:
                    img_generator = generate_image_stream(prompts_to_generate, size=img_size)
                else:
                    img_generator = generate_image_stream(prompts_to_generate[0], n=img_n, size=img_size)
                
                async for prompt_used, url in img_generator:
                     yield {
                        "type": "image_insertion", 
                        "url": url, 
                        "prompt": prompt_used
                    }

            except Exception as e:
                logger.error(f"Image generation failed: {e}")
                yield {"type": "error", "message": f"图片生成失败: {str(e)}"}

    if media_config.get("video"):
        vid_match = re.search(r"\[MEDIA_PROMPT_VIDEO\]:\s*(.*)", full_response, re.DOTALL)
        
        if vid_match:
            raw_prompt = vid_match.group(1)
            vid_prompt = re.split(r"\n|\[|---", raw_prompt)[0].strip()
            logger.info(f"Found Video Prompt: {vid_prompt}")
            
            yield {"type": "status", "message": "🎬 正在生成视频..."}
            await asyncio.sleep(0.01)
            
            try:
                vid_opts = media_config.get("video_options", {})
                vid_duration = int(vid_opts.get("duration", 5))
                vid_ratio = vid_opts.get("aspect_ratio", "16:9")
                
                vid_url = await generate_video(vid_prompt, duration=vid_duration, ratio=vid_ratio)
                if vid_url:
                    yield {"type": "media", "media_type": "video", "url": vid_url}
            except Exception as e:
                logger.error(f"Video generation failed: {e}")
                yield {"type": "error", "message": f"视频生成失败: {str(e)}"}

    yield {"type": "done"}

async def format_content_stream(content: str, instruction: str) -> AsyncGenerator[dict, None]:
    """
    Format existing content based on instruction (Streaming).
    """
    prompt = FORMAT_PROMPT.replace(
        "{instruction}", instruction
    ).replace(
        "{content}", content
    )
    
    async for chunk in call_llm_stream(
        prompt=prompt,
        system_prompt="You are a professional content formatter."
    ):
        yield {"type": "text", "content": chunk}
        
    yield {"type": "done"}

async def refine_content_stream(content: str, instruction: str, style_profile: dict) -> AsyncGenerator[dict, None]:
    """
    Refine existing content based on instruction and style (Streaming).
    """
    REFINE_PROMPT = """
# 角色设定
你是一个专业的写作顾问。请根据以下要求润色这篇文章。

# 用户风格档案
{style_profile}

# 润色要求
{instruction}

# 原文
{content}

请直接输出润色后的内容（Markdown格式）：
"""
    prompt = REFINE_PROMPT.replace(
        "{style_profile}", json.dumps(style_profile, ensure_ascii=False)
    ).replace(
        "{instruction}", instruction
    ).replace(
        "{content}", content
    )
    
    async for chunk in call_llm_stream(
        prompt=prompt,
        system_prompt="You are a professional writing coach."
    ):
        yield {"type": "text", "content": chunk}
        
    yield {"type": "done"}
