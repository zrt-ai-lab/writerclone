import httpx
from app.core.config import settings
import json
import logging
from typing import AsyncGenerator

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def call_llm(prompt: str, system_prompt: str = "You are a helpful assistant.") -> str:
    logger.info(f"🤖 Calling LLM ({settings.LLM_MODEL})...")
    logger.info(f"Prompt length: {len(prompt)} chars")
    
    headers = {
        "Authorization": f"Bearer {settings.LLM_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": settings.LLM_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7
    }
    
    try:
        async with httpx.AsyncClient(timeout=120.0) as client: # Increased timeout to 120s
            response = await client.post(
                f"{settings.LLM_BASE_URL}/chat/completions",
                headers=headers,
                json=data
            )
            response.raise_for_status()
            result = response.json()
            content = result["choices"][0]["message"]["content"]
            logger.info("✅ LLM Response received!")
            return content
    except Exception as e:
        logger.error(f"❌ LLM Call failed: {str(e)}")
        raise e

async def call_llm_stream(prompt: str, system_prompt: str = "You are a helpful assistant.") -> AsyncGenerator[str, None]:
    """
    Stream response from LLM.
    """
    logger.info(f"🤖 Calling LLM Stream ({settings.LLM_MODEL})...")
    
    headers = {
        "Authorization": f"Bearer {settings.LLM_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": settings.LLM_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7,
        "stream": True
    }
    
    try:
        # Increase timeout to 300s for long content generation
        async with httpx.AsyncClient(timeout=300.0) as client:
            async with client.stream("POST", f"{settings.LLM_BASE_URL}/chat/completions", headers=headers, json=data) as response:
                response.raise_for_status()
                
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        line = line[6:]  # Remove "data: " prefix
                        if line.strip() == "[DONE]":
                            logger.info("✅ LLM Stream received [DONE]")
                            break
                        try:
                            chunk_json = json.loads(line)
                            if len(chunk_json["choices"]) > 0:
                                finish_reason = chunk_json["choices"][0].get("finish_reason")
                                if finish_reason:
                                    logger.info(f"ℹ️ LLM Stream finished with reason: {finish_reason}")
                                    
                                delta = chunk_json["choices"][0].get("delta", {})
                                content = delta.get("content", "")
                                if content:
                                    yield content
                        except json.JSONDecodeError:
                            continue
    except Exception as e:
        logger.error(f"❌ LLM Stream Call failed: {str(e)}")
        yield f"\n[SYSTEM ERROR: {str(e)}]"
