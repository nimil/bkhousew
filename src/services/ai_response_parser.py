"""
AI 响应解析
"""
import json
import logging
from typing import Optional

logger = logging.getLogger(__name__)


def parse_ai_response(response_text: str) -> Optional[dict]:
    """解析 AI 响应为结构化数据"""
    if not response_text:
        return None

    # 尝试直接解析 JSON
    try:
        return json.loads(response_text)
    except json.JSONDecodeError:
        pass

    # 尝试从 Markdown 代码块中提取 JSON
    import re
    json_match = re.search(r'```(?:json)?\s*\n?(.*?)\n?```', response_text, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group(1).strip())
        except json.JSONDecodeError:
            pass

    # 尝试找到第一个 { 到最后一个 }
    first_brace = response_text.find('{')
    last_brace = response_text.rfind('}')
    if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
        try:
            return json.loads(response_text[first_brace:last_brace + 1])
        except json.JSONDecodeError:
            pass

    logger.warning(f"Failed to parse AI response as JSON: {response_text[:200]}")
    return {"is_recommended": False, "summary": response_text[:200], "analysis_source": "ai_fallback"}
