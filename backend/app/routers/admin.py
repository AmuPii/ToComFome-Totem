"""Rotas de administração (usadas pelo app Gerenciador).

Todas exigem o header `X-Admin-Token`. Os CRUDs são gerados por uma fábrica
(`crud_router`) para não repetir o mesmo código para cada tabela.
"""

# Atenção: NÃO usar `from __future__ import annotations` aqui. A fábrica
# `crud_router` anota parâmetros com schemas recebidos como variáveis locais,
# e o FastAPI precisa das anotações reais (não strings) para resolvê-los.

import uuid
from typing import Annotated, Any

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import Base
from ..deps import DbSession, get_settings, require_admin
from ..config import Settings
from ..models import AppSetting, Category, Combo, PizzaOption, Product, RouletteItem
from ..schemas import (
    CategoryAdminOut,
    CategoryCreate,
    CategoryUpdate,
    ComboAdminOut,
    ComboCreate,
    ComboUpdate,
    PizzaOptionAdminOut,
    PizzaOptionCreate,
    PizzaOptionUpdate,
    ProductAdminOut,
    ProductCreate,
    ProductUpdate,
    RouletteItemAdminOut,
    RouletteItemCreate,
    RouletteItemUpdate,
    SettingOut,
    SettingUpdate,
    UploadOut,
)
from ..services.settings_service import upsert_setting

router = APIRouter(prefix="/api/admin", tags=["admin"], dependencies=[Depends(require_admin)])


def crud_router(
    *,
    model: type[Base],
    path: str,
    create_schema: type[BaseModel],
    update_schema: type[BaseModel],
    out_schema: type[BaseModel],
    label: str,
) -> APIRouter:
    """Gera GET (lista/item), POST, PUT e DELETE para um modelo."""
    r = APIRouter(prefix=f"/{path}")
    order_cols = [c for c in (getattr(model, "sort_order", None), model.id) if c is not None]

    def _get_or_404(db: Session, item_id: int):
        obj = db.get(model, item_id)
        if obj is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, f"{label} {item_id} não encontrado(a).")
        return obj

    @r.get("", response_model=list[out_schema], name=f"list_{path}")
    def list_items(db: DbSession):
        return db.scalars(select(model).order_by(*order_cols)).all()

    @r.get("/{item_id}", response_model=out_schema, name=f"get_{path}")
    def get_item(item_id: int, db: DbSession):
        return _get_or_404(db, item_id)

    @r.post("", response_model=out_schema, status_code=status.HTTP_201_CREATED, name=f"create_{path}")
    def create_item(payload: create_schema, db: DbSession):  # type: ignore[valid-type]
        obj = model(**payload.model_dump())
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    @r.put("/{item_id}", response_model=out_schema, name=f"update_{path}")
    def update_item(item_id: int, payload: update_schema, db: DbSession):  # type: ignore[valid-type]
        obj = _get_or_404(db, item_id)
        # Atualização parcial: só altera os campos enviados.
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(obj, field, value)
        db.commit()
        db.refresh(obj)
        return obj

    @r.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT, name=f"delete_{path}")
    def delete_item(item_id: int, db: DbSession) -> None:
        db.delete(_get_or_404(db, item_id))
        db.commit()

    return r


for _cfg in (
    dict(model=Category, path="categories", create_schema=CategoryCreate, update_schema=CategoryUpdate, out_schema=CategoryAdminOut, label="Categoria"),
    dict(model=Product, path="products", create_schema=ProductCreate, update_schema=ProductUpdate, out_schema=ProductAdminOut, label="Produto"),
    dict(model=Combo, path="combos", create_schema=ComboCreate, update_schema=ComboUpdate, out_schema=ComboAdminOut, label="Combo"),
    dict(model=PizzaOption, path="pizza-options", create_schema=PizzaOptionCreate, update_schema=PizzaOptionUpdate, out_schema=PizzaOptionAdminOut, label="Opção de pizza"),
    dict(model=RouletteItem, path="roulette-items", create_schema=RouletteItemCreate, update_schema=RouletteItemUpdate, out_schema=RouletteItemAdminOut, label="Item da roleta"),
):
    router.include_router(crud_router(**_cfg))


# --------------------------------------------------------------------------- #
# Configurações
# --------------------------------------------------------------------------- #


@router.get("/settings", response_model=list[SettingOut])
def list_settings(db: DbSession):
    return db.scalars(select(AppSetting).order_by(AppSetting.key)).all()


@router.put("/settings/{key}", response_model=SettingOut)
def put_setting(key: str, payload: SettingUpdate, db: DbSession):
    return upsert_setting(db, key, payload.value, payload.description, payload.public)


@router.delete("/settings/{key}", status_code=status.HTTP_204_NO_CONTENT)
def delete_setting(key: str, db: DbSession) -> None:
    setting = db.get(AppSetting, key)
    if setting is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Configuração não encontrada.")
    db.delete(setting)
    db.commit()


# --------------------------------------------------------------------------- #
# Upload de imagens
# --------------------------------------------------------------------------- #

ALLOWED_IMAGE_TYPES = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/webp": ".webp",
    "image/gif": ".gif",
}
# Assinaturas binárias ("magic numbers") — não confiar só no content-type enviado.
MAGIC_NUMBERS = {
    ".png": (b"\x89PNG\r\n\x1a\n",),
    ".jpg": (b"\xff\xd8\xff",),
    ".gif": (b"GIF87a", b"GIF89a"),
    ".webp": (b"RIFF",),
}
MAX_UPLOAD_BYTES = 5 * 1024 * 1024


@router.post("/uploads", response_model=UploadOut, status_code=status.HTTP_201_CREATED)
async def upload_image(
    file: Annotated[UploadFile, File(description="Imagem PNG, JPG, WEBP ou GIF (até 5 MB)")],
    settings: Annotated[Settings, Depends(get_settings)],
) -> Any:
    ext = ALLOWED_IMAGE_TYPES.get(file.content_type or "")
    if ext is None:
        raise HTTPException(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "Formato de imagem não suportado.")

    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, "Imagem maior que 5 MB.")
    if not content.startswith(MAGIC_NUMBERS[ext]):
        raise HTTPException(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "Conteúdo não corresponde a uma imagem válida.")

    filename = f"{uuid.uuid4().hex}{ext}"  # nome gerado: evita colisão e path traversal
    settings.uploads_dir.mkdir(parents=True, exist_ok=True)
    (settings.uploads_dir / filename).write_bytes(content)
    return UploadOut(url=f"/uploads/{filename}", filename=filename, size_bytes=len(content))
