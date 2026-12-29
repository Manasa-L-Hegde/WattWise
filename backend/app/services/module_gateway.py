import httpx
from fastapi import HTTPException

async def call_module(base_url: str, path: str, payload: dict, module: str):
    if not base_url:
        raise HTTPException(
            status_code=503,
            detail=f"{module} module is not connected yet. Configure its service URL in backend/.env.",
        )
    try:
        async with httpx.AsyncClient(timeout=90) as client:
            response = await client.post(f"{base_url.rstrip('/')}/{path.lstrip('/')}", json=payload)
            response.raise_for_status()
            return response.json()
    except httpx.HTTPStatusError as exc:
        raise HTTPException(502, f"{module} module returned HTTP {exc.response.status_code}.")
    except httpx.HTTPError:
        raise HTTPException(502, f"Could not connect to the {module} module.")
