"""
Prompt 管理 API
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from src.api.dependencies import verify_token
from src.prompt_utils import list_prompts, get_prompt, update_prompt, create_prompt, delete_prompt

router = APIRouter(prefix="/api/prompts", tags=["prompts"])


class PromptCreate(BaseModel):
    name: str
    content: str


class PromptUpdate(BaseModel):
    content: str


@router.get("")
async def list_all_prompts(_=Depends(verify_token)):
    return list_prompts()


@router.get("/{name}")
async def get_prompt_content(
    name: str,
    _=Depends(verify_token),
):
    content = get_prompt(name)
    if content is None:
        raise HTTPException(status_code=404, detail="Prompt not found")
    return {"name": name, "content": content}


@router.post("")
async def create_new_prompt(
    data: PromptCreate,
    _=Depends(verify_token),
):
    try:
        create_prompt(data.name, data.content)
        return {"message": "Prompt created"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{name}")
async def update_existing_prompt(
    name: str,
    data: PromptUpdate,
    _=Depends(verify_token),
):
    if get_prompt(name) is None:
        raise HTTPException(status_code=404, detail="Prompt not found")
    update_prompt(name, data.content)
    return {"message": "Prompt updated"}


@router.delete("/{name}")
async def delete_existing_prompt(
    name: str,
    _=Depends(verify_token),
):
    try:
        delete_prompt(name)
        return {"message": "Prompt deleted"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
