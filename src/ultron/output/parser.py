"""
Structured Output Parser — Extracts Pydantic models from LLM output
"""

import json
import re
from typing import Optional, Type, TypeVar
from pydantic import BaseModel, ValidationError

from .schemas import AgentResponse, ResponseType, CodeChange

T = TypeVar('T', bound=BaseModel)


def parse_structured_output(content: str, model: Type[T] = AgentResponse) -> Optional[T]:
    """
    Parse LLM output into structured Pydantic model.
    Handles JSON blocks, markdown code fences, and partial output.
    """
    if not content:
        return None
    
    # Try to find JSON in markdown code fences
    json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', content, re.DOTALL)
    if json_match:
        json_str = json_match.group(1)
    else:
        # Try to find bare JSON object with response_type
        json_match = re.search(r'(\{.*"response_type".*\})', content, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
        else:
            # Last resort: assume entire content is JSON
            json_str = content.strip()
    
    try:
        data = json.loads(json_str)
        return model.model_validate(data)
    except (json.JSONDecodeError, ValidationError) as e:
        # Try to repair common issues
        repaired = _repair_json(json_str)
        if repaired:
            try:
                data = json.loads(repaired)
                return model.model_validate(data)
            except Exception:
                pass
    
    return None


def _repair_json(json_str: str) -> Optional[str]:
    """Attempt to repair common JSON issues"""
    # Fix trailing commas
    json_str = re.sub(r',(\s*[}\]])', r'\1', json_str)
    
    # Fix unescaped newlines in strings
    json_str = re.sub(r'(?<!\\)\n', '\\n', json_str)
    
    # Ensure proper closing
    open_braces = json_str.count('{')
    close_braces = json_str.count('}')
    if open_braces > close_braces:
        json_str += '}' * (open_braces - close_braces)
    
    open_brackets = json_str.count('[')
    close_brackets = json_str.count(']')
    if open_brackets > close_brackets:
        json_str += ']' * (open_brackets - close_brackets)
    
    return json_str


def extract_code_changes(content: str) -> list[CodeChange]:
    """Extract code changes from mixed content"""
    response = parse_structured_output(content)
    if response and response.response_type == ResponseType.CODE_CHANGES:
        return response.changes
    return []