"""
房源结果查询 API
"""
from typing import List, Optional
import urllib.parse
import httpx
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse, Response

from src.domain.models.task import HouseResult
from src.api.dependencies import (
    get_result_storage, get_result_export, get_result_blacklist,
    get_price_history, verify_token,
)
from src.services.result_storage_service import ResultStorageService
from src.services.result_export_service import ResultExportService
from src.services.result_blacklist_service import ResultBlacklistService
from src.services.price_history_service import PriceHistoryService

router = APIRouter(prefix="/api/results", tags=["results"])


@router.get("")
async def list_results(
    task_id: Optional[int] = Query(None),
    task_name: Optional[str] = Query(None),
    keyword: Optional[str] = Query(None),
    is_recommended: Optional[bool] = Query(None),
    house_type: Optional[str] = Query(None),
    min_price: Optional[float] = Query(None),
    max_price: Optional[float] = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    storage: ResultStorageService = Depends(get_result_storage),
    _=Depends(verify_token),
):
    results = storage.get_results(
        task_id=task_id,
        task_name=task_name,
        keyword=keyword,
        is_recommended=is_recommended,
        house_type=house_type,
        min_price=min_price,
        max_price=max_price,
        limit=limit,
        offset=offset,
    )
    total = storage.count_results(
        task_id=task_id, task_name=task_name, keyword=keyword, is_recommended=is_recommended,
        house_type=house_type, min_price=min_price, max_price=max_price,
    )
    return {"items": results, "total": total, "limit": limit, "offset": offset}


# 注意：静态路径必须放在动态路径 /{result_id} 之前，否则会被吞噬

@router.get("/export/csv")
async def export_csv(
    task_id: Optional[int] = Query(None),
    task_name: Optional[str] = Query(None),
    keyword: Optional[str] = Query(None),
    is_recommended: Optional[bool] = Query(None),
    house_type: Optional[str] = Query(None),
    min_price: Optional[float] = Query(None),
    max_price: Optional[float] = Query(None),
    export: ResultExportService = Depends(get_result_export),
    _=Depends(verify_token),
):
    csv_content = export.export_csv(
        task_id=task_id, task_name=task_name, keyword=keyword, is_recommended=is_recommended,
        house_type=house_type, min_price=min_price, max_price=max_price,
    )
    return StreamingResponse(
        iter([csv_content]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=housewatch_results.csv"},
    )


@router.get("/community-trend")
async def get_community_trend(
    community: str = Query(...),
    district: str = Query(""),
    days: int = Query(30, ge=1, le=365),
    price_service: PriceHistoryService = Depends(get_price_history),
    _=Depends(verify_token),
):
    return price_service.get_community_price_trend(community, district, days=days)


@router.get("/price-history/{house_id}")
async def get_price_history(
    house_id: str,
    days: int = Query(30, ge=1, le=365),
    price_service: PriceHistoryService = Depends(get_price_history),
    _=Depends(verify_token),
):
    return price_service.get_price_history(house_id, days=days)


@router.get("/{result_id}")
async def get_result(
    result_id: int,
    storage: ResultStorageService = Depends(get_result_storage),
    _=Depends(verify_token),
):
    result = storage.get_result_by_id(result_id)
    if not result:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Result not found")
    return result


@router.delete("/{result_id}")
async def delete_result(
    result_id: int,
    storage: ResultStorageService = Depends(get_result_storage),
    _=Depends(verify_token),
):
    if not storage.delete_result(result_id):
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Result not found")
    return {"message": "Result deleted"}


@router.post("/{result_id}/blacklist")
async def blacklist_result(
    result_id: int,
    blacklist: ResultBlacklistService = Depends(get_result_blacklist),
    _=Depends(verify_token),
):
    if not blacklist.blacklist(result_id):
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Result not found")
    return {"message": "Result blacklisted"}


@router.post("/{result_id}/unblacklist")
async def unblacklist_result(
    result_id: int,
    blacklist: ResultBlacklistService = Depends(get_result_blacklist),
    _=Depends(verify_token),
):
    if not blacklist.unblacklist(result_id):
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Result not found")
    return {"message": "Result unblacklisted"}


# ==================== 图片代理 ====================

# 图片代理不需要认证，因为图片 URL 本身就是公开的，只是需要绕过 Referer 防盗链
@router.get("/image-proxy")
async def image_proxy(
    url: str = Query(..., description="贝壳图片 URL"),
):
    """图片代理 - 绕过贝壳 CDN 的 Referer 防盗链

    前端将图片 URL 通过此代理获取，后端添加正确的 Referer 头来请求图片。
    """
    if not url:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail="Missing url parameter")

    # 只允许代理贝壳相关域名图片
    allowed_domains = ["ke.com", "ke-image.ljcdn.com", "lianjia.com", "ljcdn.com"]
    parsed = urllib.parse.urlparse(url)
    if not any(domain in parsed.hostname for domain in allowed_domains):
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Domain not allowed")

    try:
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
            resp = await client.get(
                url,
                headers={
                    "Referer": "https://ke.com/",
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
                    "Accept": "image/webp,image/apng,image/*,*/*;q=0.8",
                },
            )
            if resp.status_code != 200:
                from fastapi import HTTPException
                raise HTTPException(status_code=resp.status_code, detail="Failed to fetch image")

            content_type = resp.headers.get("content-type", "image/jpeg")
            return Response(
                content=resp.content,
                media_type=content_type,
                headers={
                    "Cache-Control": "public, max-age=86400",  # 缓存 24 小时
                    "Access-Control-Allow-Origin": "*",
                },
            )
    except httpx.TimeoutException:
        from fastapi import HTTPException
        raise HTTPException(status_code=504, detail="Image fetch timeout")
    except Exception as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=f"Failed to fetch image: {str(e)}")
