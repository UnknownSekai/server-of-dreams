import json
import random
import re
import string
import time
from pathlib import Path

import db.user as db_user
from helpers.config import config
from helpers.shops import MUSIC_UNLOCK_ITEM_ID
from helpers.user_hash import hash_id

_SEED = json.loads(
    (Path(__file__).resolve().parent / "default_account.json").read_text(
        encoding="utf-8"
    )
)
_ACCOUNT_ENTITIES = {
    "User",
    "UserProfile",
    "HomeDisplayPreference",
    "UserPreference",
    "UserBonus",
    "Currency",
    "Restriction",
    "Notification",
}
_INBOX_TTL_MICROS = 30 * 86400 * 1_000_000


def _table(type_name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "_", type_name).lower()


def _invitation_code() -> str:
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=10))


async def create_default_user_data(conn, user_id: int, name: str) -> None:
    now = int(time.time() * 1_000_000)
    for type_name, rows in _SEED.items():
        upsert = getattr(db_user, f"upsert_{_table(type_name)}", None)
        if upsert is None:
            continue
        sql = None
        args_seq = []
        for row in rows:
            row = dict(row)
            if type_name in _ACCOUNT_ENTITIES:
                row["id"] = user_id
            if type_name == "User":
                row["hashUserId"] = hash_id(user_id)
                row["gameStartAt"] = now
                row["maxStaminaRestoredAt"] = now
            if type_name == "UserProfile":
                row["name"] = name
            if type_name == "FriendInvitation":
                row["invitationCode"] = _invitation_code()
            if type_name == "MissionPass":
                row["id"] = random.randint(1_000_000, 999_999_999)
            if type_name == "DailyLimit":
                row["lastRefreshedAt"] = now
            if (
                type_name == "Inbox"
            ):
                row["sentAt"] = now
                row["receiveLimitAt"] = now + _INBOX_TTL_MICROS
            query = upsert(user_id, row)
            sql = query.sql
            args_seq.append(query.args)
        if sql is not None:
            await conn.execute_batch(sql, args_seq)

    if config.get("grant_music_tickets"):
        await conn.execute(
            db_user.increment_item_stock(user_id, MUSIC_UNLOCK_ITEM_ID, 100_000)
        )
