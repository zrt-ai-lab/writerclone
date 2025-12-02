from app.core.llm import call_llm
from app.core.prompts import STYLE_ANALYSIS_PROMPT
import json
import re
import logging

logger = logging.getLogger(__name__)

async def analyze_style(articles: list[str]) -> dict:
    """
    Analyze the style of the provided articles using LLM.
    """
    logger.info(f"🔍 Analyzing style for {len(articles)} articles...")
    
    # Combine articles into a single text block
    combined_articles = "\n\n---\n\n".join(articles[:20]) # Limit to 20 articles context
    
    # Use replace instead of format to avoid KeyError due to JSON braces in prompt
    prompt = STYLE_ANALYSIS_PROMPT.replace("{user_articles}", combined_articles)
    
    response_text = await call_llm(
        prompt=prompt,
        system_prompt="You are an expert writing style analyst. Output strictly valid JSON."
    )
    
    # Clean up response if it contains markdown code blocks
    cleaned_text = response_text.strip()
    if "```json" in cleaned_text:
        cleaned_text = cleaned_text.split("```json")[1].split("```")[0]
    elif "```" in cleaned_text:
        cleaned_text = cleaned_text.split("```")[1].split("```")[0]
        
    try:
        return json.loads(cleaned_text)
    except json.JSONDecodeError:
        # Fallback in case of bad JSON, returns a simplified structure or the raw text in a wrapper
        print(f"Failed to parse JSON: {cleaned_text}")
        return {
            "error": "Failed to parse style analysis results",
            "raw_response": response_text,
            "language_style": {},
            "content_characteristics": {},
            "personal_tags": [],
            "typical_quotes": [],
            "writing_advice": "Could not analyze style automatically."
        }
