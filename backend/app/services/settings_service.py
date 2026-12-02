"""Leitura e escrita das configurações chave/valor (`app_settings`)."""

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import AppSetting


def get_setting(db: Session, key: str, default: Any = None) -> Any:
    setting = db.get(AppSetting, key)
    return default if setting is None else setting.value


def get_public_settings(db: Session) -> dict[str, Any]:
    rows = db.scalars(select(AppSetting).where(AppSetting.public.is_(True)).order_by(AppSetting.key))
    return {row.key: row.value for row in rows}


def upsert_setting(
    db: Session,
    key: str,
    value: Any,
    description: str | None = None,
    public: bool | None = None,
) -> AppSetting:
    setting = db.get(AppSetting, key)
    if setting is None:
        setting = AppSetting(key=key, value=value, description=description, public=public is not False)
        db.add(setting)
    else:
        setting.value = value
        if description is not None:
            setting.description = description
        if public is not None:
            setting.public = public
    db.commit()
    db.refresh(setting)
    return setting
