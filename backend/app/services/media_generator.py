import httpx
import logging
import json
import asyncio
from typing import AsyncGenerator
from app.core.config import settings

logger = logging.getLogger(__name__)

async def _generate_single_image_request(client, url, headers, payload) -> list[str]:
    """Helper to make a single request to image API"""
    try:
        response = await client.post(url, headers=headers, json=payload)
        
        if response.status_code != 200:
            logger.error(f"Image generation API error: {response.status_code} - {response.text}")
            if response.status_code == 403:
                logger.error(f"Tip: Please check if your API Key has permission for model '{payload.get('model')}'.")
            return []
            
        result = response.json()
        urls = []
        if "data" in result:
            for item in result["data"]:
                if "url" in item:
                    urls.append(item["url"])
        return urls
    except Exception as e:
        logger.error(f"Single image request failed: {str(e)}")
        return []

async def generate_image(prompt: str | list[str], n: int = 1, size: str = "1024x1024") -> list[str]:
    """
    Generate images using strict configuration.
    """
    if not settings.IMAGE_API_URL:
        raise ValueError("Configuration Error: IMAGE_API_URL is not set in .env")

    url = settings.IMAGE_API_URL
    
    headers = {
        "Authorization": f"Bearer {settings.IMAGE_API_KEY}",
        "Content-Type": "application/json"
    }
    
    # Map aspect ratios to pixel dimensions
    size_map = {
        "1:1": "1024x1024",
        "16:9": "1792x1024", 
        "9:16": "1024x1792", 
        "4:3": "1024x768",
        "3:4": "768x1024",
    }
    if "x" in size:
        final_size = size
    else:
        final_size = size_map.get(size, "1024x1024")

    async with httpx.AsyncClient(timeout=60.0) as client:
        tasks = []

        if isinstance(prompt, list):
            logger.info(f"Generating images for {len(prompt)} distinct prompts")
            for p in prompt:
                payload = {
                    "model": settings.IMAGE_MODEL_NAME,
                    "prompt": p,
                    "size": final_size,
                    "n": 1,
                    "response_format": "url"
                }
                tasks.append(_generate_single_image_request(client, url, headers, payload))
        else:
            n = max(1, min(n, 10))
            logger.info(f"Generating {n} variations for single prompt")
            for _ in range(n):
                payload = {
                    "model": settings.IMAGE_MODEL_NAME,
                    "prompt": prompt,
                    "size": final_size,
                    "n": 1, 
                    "response_format": "url"
                }
                tasks.append(_generate_single_image_request(client, url, headers, payload))
        
        results = await asyncio.gather(*tasks)
        all_urls = [url for sublist in results for url in sublist]
        
        if not all_urls:
             logger.warning("No image URLs generated from any request.")
             
        logger.info(f"Successfully generated {len(all_urls)} images total")
        return all_urls

async def generate_image_stream(prompt: str | list[str], n: int = 1, size: str = "1024x1024") -> AsyncGenerator[tuple[str, str], None]:
    """
    Generate images (Stream as completed).
    """
    if not settings.IMAGE_API_URL:
        raise ValueError("Configuration Error: IMAGE_API_URL is not set in .env")

    url = settings.IMAGE_API_URL

    headers = {
        "Authorization": f"Bearer {settings.IMAGE_API_KEY}",
        "Content-Type": "application/json"
    }
    
    size_map = {
        "1:1": "1024x1024",
        "16:9": "1792x1024", 
        "9:16": "1024x1792",
        "4:3": "1024x1024",
        "3:4": "1024x1024",
    }
    if "x" in size:
        final_size = size
    else:
        final_size = size_map.get(size, "1024x1024")

    async def _request_with_context(p_str, c, u, h, pl):
        res_urls = await _generate_single_image_request(c, u, h, pl)
        return p_str, res_urls

    async with httpx.AsyncClient(timeout=60.0) as client:
        tasks = []
        
        if isinstance(prompt, list):
            for p in prompt:
                payload = {
                    "model": settings.IMAGE_MODEL_NAME,
                    "prompt": p,
                    "size": final_size,
                    "n": 1,
                    "response_format": "url"
                }
                tasks.append(_request_with_context(p, client, url, headers, payload))
        else:
            n = max(1, min(n, 10))
            for _ in range(n):
                payload = {
                    "model": settings.IMAGE_MODEL_NAME,
                    "prompt": prompt,
                    "size": final_size,
                    "n": 1, 
                    "response_format": "url"
                }
                tasks.append(_request_with_context(prompt, client, url, headers, payload))
        
        for completed_task in asyncio.as_completed(tasks):
            try:
                p_str, urls = await completed_task
                for img_url in urls:
                    yield p_str, img_url
            except Exception as e:
                logger.error(f"Stream error in as_completed: {e}")


async def generate_video(prompt: str, duration: int = 5, ratio: str = "16:9") -> str | None:
    """
    Generate video using strict configuration.
    """
    if not settings.VIDEO_API_URL:
        logger.warning("Video generation skipped: VIDEO_API_URL is not set in .env")
        return None
        
    url = settings.VIDEO_API_URL
    
    headers = {
        "Authorization": f"Bearer {settings.VIDEO_API_KEY}",
        "Content-Type": "application/json"
    }

    full_prompt = prompt
    if ratio == "16:9":
        full_prompt += ", wide cinematic shot, 16:9 aspect ratio"
    elif ratio == "9:16":
        full_prompt += ", vertical video, portrait mode, 9:16 aspect ratio"
        
    # Resolution mapping for video
    # If ratio is already a resolution string (e.g. "480x320"), use it directly.
    if "x" in ratio:
        final_resolution = ratio
    else:
        video_resolution_map = {
            "16:9": "832x480",   
            "9:16": "480x832",   
            "1:1": "512x512",    
            "4:3": "640x480",    
            "3:4": "480x640"
        }
        final_resolution = video_resolution_map.get(ratio, "832x480")

    payload = {
        "model": settings.VIDEO_MODEL_NAME,
        "prompt": full_prompt,
        "response_format": "b64_json",
        # Try 'size' instead of 'resolution' as 'resolution' causes OneAPI to error with image_missing
        "size": final_resolution, 
        "n": 1
    }

    logger.info(f"Generating video with prompt: {prompt[:50]}...")
    logger.info(f"Video Payload: {json.dumps(payload, ensure_ascii=False)}")
    
    async with httpx.AsyncClient(timeout=600.0) as client:
        try:
            logger.info(f"Sending video generation request to: {url}")
            response = await client.post(url, headers=headers, json=payload)
            
            if response.status_code != 200:
                logger.error(f"Video generation API error: {response.status_code} - {response.text}")
                if response.status_code == 403:
                    logger.error(f"Tip: Please check if your API Key has permission for model '{payload.get('model')}'.")
                return None
                
            result = response.json()
            
            video_data = None
            if "data" in result and isinstance(result["data"], list) and len(result["data"]) > 0:
                first_item = result["data"][0]
                if "b64_json" in first_item:
                    video_data = first_item["b64_json"]
                elif "url" in first_item:
                    return first_item["url"]
            
            if video_data:
                if not video_data.startswith("data:"):
                    return f"data:video/mp4;base64,{video_data}"
                return video_data

            return None
            
        except Exception as e:
            logger.error(f"Unexpected error during video generation: {str(e)}")
            return None
