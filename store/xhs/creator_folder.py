import json
import os
import re
import threading
from pathlib import Path

import config


_LOCK = threading.Lock()


def get_xhs_root() -> Path:
    if config.SAVE_DATA_PATH:
        return Path(config.SAVE_DATA_PATH) / "xhs"
    return Path("data") / "xhs"


def sanitize_folder_name(name: str) -> str:
    name = re.sub(r'[\x00-\x1f/:*?"<>|]', "_", str(name or "").strip())
    return name.rstrip(". ")[:80]


def _index_file() -> Path:
    return get_xhs_root() / ".creator_folders.json"


def _load_index() -> dict:
    try:
        with _index_file().open("r", encoding="utf-8") as file:
            data = json.load(file)
            return data if isinstance(data, dict) else {}
    except (FileNotFoundError, OSError, json.JSONDecodeError):
        return {}


def _save_index(data: dict) -> None:
    root = get_xhs_root()
    root.mkdir(parents=True, exist_ok=True)
    target = _index_file()
    temporary = target.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.flush()
        os.fsync(file.fileno())
    os.replace(temporary, target)


def get_creator_folder(user_id: str, nickname: str = "") -> Path:
    """Return the permanent folder assigned to a creator ID."""
    user_id = str(user_id or "").strip()
    nickname = sanitize_folder_name(nickname)
    if not user_id:
        raise ValueError("creator user_id is empty")

    root = get_xhs_root()
    root.mkdir(parents=True, exist_ok=True)

    with _LOCK:
        index = _load_index()
        record = index.get(user_id)
        if record is not None:
            if isinstance(record, str):
                folder_name = sanitize_folder_name(record) or user_id
                record = {
                    "folder_name": folder_name,
                    "latest_nickname": nickname,
                }
                index[user_id] = record
                _save_index(index)
            else:
                folder_name = sanitize_folder_name(record.get("folder_name")) or user_id
                if nickname and record.get("latest_nickname") != nickname:
                    record["latest_nickname"] = nickname
                    _save_index(index)
            return root / folder_name

        # A failed profile lookup must not permanently claim an ID-named folder.
        if not nickname:
            return root / user_id

        folder_name = nickname
        claimed_names = {
            value if isinstance(value, str) else value.get("folder_name")
            for value in index.values()
        }
        if folder_name in claimed_names:
            folder_name = f"{folder_name}_{user_id[-8:]}"

        index[user_id] = {
            "folder_name": folder_name,
            "latest_nickname": nickname,
        }
        _save_index(index)
        return root / folder_name
