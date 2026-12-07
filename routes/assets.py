from fastapi import APIRouter, Response
from fastapi.responses import RedirectResponse
from starlette.exceptions import HTTPException

from helpers.assets import (
    bundle,
    catalog_br,
    catalog_hash,
    local_assets_enabled,
    notation,
    official_notation_url,
    official_static_url,
    official_url,
    static_content,
)

router = APIRouter(tags=["Assets"], include_in_schema=False)


def _octet(result) -> Response:
    body, content_md5 = result
    return Response(
        content=body,
        media_type="application/octet-stream",
        headers={"Content-MD5": content_md5},
    )


@router.get("/production/Notations/{music_id}/{filename}", name="Assets_Notation")
async def asset_notation(music_id: str, filename: str) -> Response:
    if local_assets_enabled():
        local = notation(music_id, filename)
        if local is not None:
            return _octet(local)
    return RedirectResponse(official_notation_url(music_id, filename), status_code=302)


@router.get("/production/static-assets/{filepath:path}", name="Assets_StaticContent")
async def asset_static_content(filepath: str) -> Response:
    if local_assets_enabled():
        local = static_content(filepath)
        if local is not None:
            return _octet(local)
    return RedirectResponse(official_static_url(filepath), status_code=302)


@router.get(
    "/production/{kind}/{platform}/{version}/{filepath:path}", name="Assets_Production"
)
async def asset_production(
    kind: str, platform: str, version: str, filepath: str
) -> Response:
    if filepath.endswith(".json.br"):
        result = catalog_br(kind, platform)
    elif filepath.endswith(".hash"):
        result = catalog_hash(kind, platform)
    else:
        if local_assets_enabled():
            local = bundle(kind, platform, filepath)
            if local is not None:
                return _octet(local)
        return RedirectResponse(
            official_url(kind, platform, version, filepath), status_code=302
        )
    if result is None:
        raise HTTPException(status_code=404)
    return _octet(result)
