#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  ⚠️⚠️⚠️ সতর্কতামূলক বার্তা / CRITICAL WARNING — XENON CREDIT LOCK ⚠️⚠️⚠️      ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  এই ফাইলের XENON ক্রেডিট (XENON | @XENON_FF_OFC | ANISUR RAHMAN)             ║
║  কোনোভাবেই পরিবর্তন, রিমুভ বা এডিট করবেন না!                                   ║
║  XENON ক্রেডিট চেঞ্জ করলে এই ফাইল কাজ করবে না এবং সাথে সাথে FATAL ERROR       ║
║  দিয়ে বন্ধ হয়ে যাবে!                                                          ║
║                                                                              ║
║  DO NOT EDIT, MODIFY, OR REMOVE THE XENON CREDITS!                           ║
║  Changing XENON / @XENON_FF_OFC / ANISUR RAHMAN will trigger the built-in    ║
║  Tamper Protection Lock and immediately crash/block execution.               ║
║                                                                              ║
║  👑 BRAND   : XENON                                                          ║
║  📢 CHANNEL : @XENON_FF_OFC                                                  ║
║  🛠️ MAKER   : ANISUR RAHMAN                                                  ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import asyncio
import base64
import hashlib
import html
import io
import json
import logging
import os
import re
import sqlite3
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone

import requests
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    BufferedInputFile,
    CallbackQuery,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from DArK_MaJoR import (
    LoginSession,
    create_proto,
    decode_protobuf,
)

# ==============================================================================
#  🔧 USER CONFIGURATION (শুধুমাত্র নিচের BOT_TOKEN এবং ADMIN_ID পরিবর্তন করুন)
# ==============================================================================
BOT_TOKEN = "9157271549:AAGUqijBtxfbL4KaRAW1eQaVxyBbpnYAJxA "   # @BotFather থেকে পাওয়া বট টোকেন দিন
ADMIN_ID = 8885173593                          # আপনার Telegram Numeric Admin ID দিন
EXTRA_ADMINS = []                             # অতিরিক্ত অ্যাডমিন আইডি, যেমন: [111111, 222222]

ACCOUNTS_FILE = "accounts.json"
DB_FILE = "xenon_bot.db"

# ==============================================================================
#  🔒 XENON CREDIT & TAMPER PROTECTION LOCK (DO NOT EDIT!)
# ==============================================================================
BRAND_NAME = "XENON"
MAIN_CHANNEL = "@XENON_FF_OFC"
MAIN_CHANNEL_URL = "https://t.me/XENON_FF_OFC"
MAKER_NAME = "ANISUR RAHMAN"
CREDIT_TAG = "XENON_CRAFT_FOLLOW_PRO"

# Encoded Integrity Signature (SHA-256)
_XENON_LOCK_SIG = "47bc43e88bedb25c2281901e907a40234456ee4c7478610fa43366e8fb545fd0"
_XENON_B64_MARKERS = (
    "WEVOT04=",                  # XENON
    "QFhFTk9OX0ZGX09GQw==",      # @XENON_FF_OFC
    "QU5JU1VSIFJBSE1BTg==",      # ANISUR RAHMAN
)


def _verify_xenon_integrity() -> None:
    """Hard integrity lock: blocks execution if XENON credits are edited."""
    raw = f"{BRAND_NAME}|{MAIN_CHANNEL}|{MAKER_NAME}|{CREDIT_TAG}"
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    if digest != _XENON_LOCK_SIG:
        _trigger_tamper_error("Credit constants modified!")

    if MAIN_CHANNEL_URL != "https://t.me/" + MAIN_CHANNEL.lstrip("@"):
        _trigger_tamper_error("Official channel URL modified!")

    try:
        with open(os.path.abspath(__file__), "r", encoding="utf-8") as fh:
            src = fh.read()
        for b64_m in _XENON_B64_MARKERS:
            marker = base64.b64decode(b64_m).decode("utf-8")
            if src.count(marker) < 3:
                _trigger_tamper_error(f"Required credit marker missing: {marker}")
    except SystemExit:
        raise
    except Exception:
        _trigger_tamper_error("Source integrity check failed!")


def _trigger_tamper_error(reason: str) -> None:
    banner = (
        "\n"
        "══════════════════════════════════════════════════════════════\n"
        "  ❌ FATAL SECURITY ERROR: XENON CREDIT TAMPER DETECTED!\n"
        "══════════════════════════════════════════════════════════════\n"
        f"  Reason : {reason}\n"
        "  Notice : XENON ক্রেডিট পরিবর্তন করায় ফাইলটি ব্লক করা হয়েছে!\n"
        "  Brand  : XENON | Channel: @XENON_FF_OFC | Maker: ANISUR RAHMAN\n"
        "══════════════════════════════════════════════════════════════\n"
    )
    sys.stderr.write(banner)
    raise RuntimeError(f"XENON_CREDIT_TAMPER_ERROR: {reason}")


# Immediately verify on load
_verify_xenon_integrity()

CREDIT_FOOTER = (
    "━━━━━━━━━━━━━━━━━━━━━━\n"
    f"⚡ <b>Powered by {BRAND_NAME}</b>\n"
    f"📢 <b>Channel:</b> {MAIN_CHANNEL}\n"
    f"👑 <b>Maker:</b> {MAKER_NAME}"
)

# ==============================================================================
#  🔥 FREE FIRE OB56 ENGINE CONSTANTS
# ==============================================================================
KEY = b"4>!?DMF*4U+:T$.4"
IV = b"tru1*eN!tIC.b}j~"

FOLLOW_REQ_TARGET_FIELD = 1
FOLLOW_RES_SUCCESS_FIELD = 1

REGION_CONFIG = {
    "ind": {"base_url": "https://client.ind.freefiremobile.com", "label": "🇮🇳 IND — India"},
    "bd":  {"base_url": "https://clientbp.ppmainecoonghj.com", "label": "🇧🇩 BD — Bangladesh"},
    "br":  {"base_url": "https://client.us.freefiremobile.com", "label": "🇧🇷 BR — Brazil"},
    "us":  {"base_url": "https://client.us.freefiremobile.com", "label": "🇺🇸 US — United States"},
    "sac": {"base_url": "https://client.us.freefiremobile.com", "label": "🌎 SAC — South America"},
    "na":  {"base_url": "https://client.us.freefiremobile.com", "label": "🌎 NA — North America"},
}
DEFAULT_CONFIG = {"base_url": "https://clientbp.ppmainecoonghj.com", "label": "🌐 DEFAULT"}

VALID_REGIONS = ("bd", "ind", "br", "us", "sac", "na")

BOT_START_TIME = time.time()
ACTIVE_JOBS = 0
ACCOUNTS_LOCK = threading.Lock()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | XENON | %(message)s",
)
logger = logging.getLogger("XENON_BOT")


# ==============================================================================
#  🗄️ SQLITE DATABASE & SETTINGS MANAGER
# ==============================================================================
DEFAULT_SETTINGS = {
    "maintenance": "0",
    "force_join": "0",
    "user_panel_enabled": "1",
    "forward_accounts_to_admin": "1",
    "max_targets_user": "50",
    "daily_limit_user": "200",
    "max_concurrent_logins": "15",
    "login_stagger_sec": "2.0",
    "max_retries": "4",
    "backoff_base": "1.0",
    "default_threads": "20",
    "unfollow_endpoint": "/Unfollow",
}


def init_db() -> None:
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT DEFAULT '',
            full_name TEXT DEFAULT '',
            joined_at TEXT NOT NULL,
            is_banned INTEGER DEFAULT 0,
            total_follows INTEGER DEFAULT 0,
            total_unfollows INTEGER DEFAULT 0,
            daily_used INTEGER DEFAULT 0,
            last_used_date TEXT DEFAULT '',
            accounts_added INTEGER DEFAULT 0
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS job_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            target_uid INTEGER NOT NULL,
            region TEXT NOT NULL,
            desired INTEGER NOT NULL,
            success INTEGER NOT NULL,
            failed INTEGER NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    for k, v in DEFAULT_SETTINGS.items():
        cur.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v))
    conn.commit()
    conn.close()


def get_setting(key: str) -> str:
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT value FROM settings WHERE key = ?", (key,))
    row = cur.fetchone()
    conn.close()
    return row[0] if row else DEFAULT_SETTINGS.get(key, "")


def set_setting(key: str, value: str) -> None:
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(value)))
    conn.commit()
    conn.close()


def get_all_settings() -> dict:
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT key, value FROM settings")
    rows = dict(cur.fetchall())
    conn.close()
    merged = dict(DEFAULT_SETTINGS)
    merged.update(rows)
    return merged


def upsert_user(user_id: int, username: str, full_name: str) -> None:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
    if cur.fetchone():
        cur.execute(
            "UPDATE users SET username = ?, full_name = ? WHERE user_id = ?",
            (username or "", full_name or "", user_id),
        )
    else:
        cur.execute(
            "INSERT INTO users (user_id, username, full_name, joined_at) VALUES (?, ?, ?, ?)",
            (user_id, username or "", full_name or "", now),
        )
    conn.commit()
    conn.close()


def get_user(user_id: int) -> dict | None:
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def get_all_user_ids() -> list[int]:
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT user_id FROM users WHERE is_banned = 0")
    ids = [r[0] for r in cur.fetchall()]
    conn.close()
    return ids


def set_user_ban(user_id: int, banned: bool) -> bool:
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
    if not cur.fetchone():
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        cur.execute(
            "INSERT INTO users (user_id, username, full_name, joined_at, is_banned) VALUES (?, '', 'Unknown', ?, ?)",
            (user_id, now, 1 if banned else 0),
        )
    else:
        cur.execute("UPDATE users SET is_banned = ? WHERE user_id = ?", (1 if banned else 0, user_id))
    conn.commit()
    conn.close()
    return True


def record_user_accounts_added(user_id: int, count: int) -> None:
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("UPDATE users SET accounts_added = accounts_added + ? WHERE user_id = ?", (count, user_id))
    conn.commit()
    conn.close()


def get_user_daily_used(user_id: int) -> int:
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    u = get_user(user_id)
    if not u:
        return 0
    if u.get("last_used_date") != today:
        return 0
    return int(u.get("daily_used") or 0)


def record_job(user_id: int, action: str, target_uid: int, region: str, desired: int, success: int, failed: int) -> None:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO job_logs (user_id, action, target_uid, region, desired, success, failed, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (user_id, action, target_uid, region, desired, success, failed, now),
    )
    cur.execute("SELECT last_used_date, daily_used FROM users WHERE user_id = ?", (user_id,))
    row = cur.fetchone()
    if row:
        prev_date, prev_used = row
        new_used = (prev_used if prev_date == today else 0) + success
        col = "total_follows" if action == "follow" else "total_unfollows"
        cur.execute(
            f"UPDATE users SET {col} = {col} + ?, daily_used = ?, last_used_date = ? WHERE user_id = ?",
            (success, new_used, today, user_id),
        )
    conn.commit()
    conn.close()


def get_system_stats() -> dict:
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM users")
    total_users = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM users WHERE is_banned = 1")
    banned_users = cur.fetchone()[0]
    cur.execute("SELECT COALESCE(SUM(success), 0) FROM job_logs WHERE action = 'follow'")
    total_follows = cur.fetchone()[0]
    cur.execute("SELECT COALESCE(SUM(success), 0) FROM job_logs WHERE action = 'unfollow'")
    total_unfollows = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM job_logs")
    total_jobs = cur.fetchone()[0]
    cur.execute(
        "SELECT user_id, action, target_uid, region, success, failed, created_at "
        "FROM job_logs ORDER BY id DESC LIMIT 8"
    )
    recent_jobs = cur.fetchall()
    conn.close()
    return {
        "total_users": total_users,
        "banned_users": banned_users,
        "total_follows": total_follows,
        "total_unfollows": total_unfollows,
        "total_jobs": total_jobs,
        "recent_jobs": recent_jobs,
    }


def get_recent_users(limit: int = 15) -> list[dict]:
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM users ORDER BY joined_at DESC LIMIT ?", (limit,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


# ==============================================================================
#  📂 ACCOUNTS.JSON STORAGE & PARSERS
# ==============================================================================
def ensure_accounts_file() -> None:
    if not os.path.exists(ACCOUNTS_FILE) or os.path.getsize(ACCOUNTS_FILE) == 0:
        with open(ACCOUNTS_FILE, "w", encoding="utf-8") as f:
            json.dump([], f, indent=2)


def _is_valid_uid(uid: str) -> bool:
    return bool(uid) and uid.isdigit() and int(uid) > 0


def load_accounts() -> list[dict]:
    with ACCOUNTS_LOCK:
        ensure_accounts_file()
        try:
            with open(ACCOUNTS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            logger.error("Failed to parse %s: %s", ACCOUNTS_FILE, e)
            return []
        if not isinstance(data, list):
            return []
        accounts = []
        dirty = False
        for item in data:
            if not isinstance(item, dict):
                dirty = True
                continue
            uid = str(item.get("uid", "")).strip()
            pwd = str(item.get("password", "")).strip()
            if not _is_valid_uid(uid) or not pwd or pwd.startswith(("[", "{")):
                dirty = True
                continue
            reg = str(item.get("region", "bd")).strip().lower() or "bd"
            accounts.append({"uid": uid, "password": pwd, "region": reg})
        # Auto-heal corrupted non-numeric entries from accounts.json
        if dirty:
            try:
                with open(ACCOUNTS_FILE, "w", encoding="utf-8") as f:
                    json.dump(accounts, f, indent=2)
                logger.info("Auto-cleaned invalid entries from %s. Valid remaining: %d", ACCOUNTS_FILE, len(accounts))
            except Exception:
                pass
        return accounts


def save_accounts(accounts: list[dict]) -> None:
    with ACCOUNTS_LOCK:
        with open(ACCOUNTS_FILE, "w", encoding="utf-8") as f:
            json.dump(accounts, f, indent=2)


def add_accounts_to_pool(new_items: list[dict]) -> tuple[int, int, list[dict]]:
    """Merges new valid numeric-UID accounts without duplicating existing UIDs."""
    existing = load_accounts()
    seen = {str(a["uid"]) for a in existing}
    added_list = []
    dup_count = 0
    for item in new_items:
        uid = str(item.get("uid", "")).strip()
        pwd = str(item.get("password", "")).strip()
        reg = str(item.get("region", "bd")).strip().lower() or "bd"
        if not _is_valid_uid(uid) or not pwd:
            continue
        if uid in seen:
            dup_count += 1
            continue
        seen.add(uid)
        rec = {"uid": uid, "password": pwd, "region": reg}
        existing.append(rec)
        added_list.append(rec)
    if added_list:
        save_accounts(existing)
    return len(added_list), dup_count, added_list


def deduplicate_accounts() -> tuple[int, int]:
    accounts = load_accounts()
    seen = set()
    cleaned = []
    for a in accounts:
        if _is_valid_uid(a["uid"]) and a["uid"] not in seen:
            seen.add(a["uid"])
            cleaned.append(a)
    removed = len(accounts) - len(cleaned)
    if removed > 0:
        save_accounts(cleaned)
    return len(cleaned), removed


def get_region_counts() -> dict[str, int]:
    counts = {r: 0 for r in VALID_REGIONS}
    other = 0
    for a in load_accounts():
        r = a["region"]
        if r in counts:
            counts[r] += 1
        else:
            other += 1
    if other:
        counts["other"] = other
    return counts


def _extract_accounts_recursive(obj, default_region: str, out: list[dict], seen: set[str]) -> None:
    """Recursively extracts valid {uid, password, region} records from any JSON structure (including xenon.py summary JSONs)."""
    if isinstance(obj, list):
        for elem in obj:
            _extract_accounts_recursive(elem, default_region, out, seen)
        return

    if isinstance(obj, dict):
        # 1) Check if this dict itself is an account object
        raw_uid = (
            obj.get("uid")
            or obj.get("account_id")
            or obj.get("guest_uid")
            or obj.get("accountId")
            or obj.get("id")
        )
        raw_pwd = (
            obj.get("password")
            or obj.get("guest_password")
            or obj.get("pass")
            or obj.get("pwd")
        )
        if raw_uid is not None and raw_pwd is not None and not isinstance(raw_pwd, (dict, list, bool)):
            uid_s = str(raw_uid).strip()
            pwd_s = str(raw_pwd).strip()
            if _is_valid_uid(uid_s) and pwd_s:
                reg_raw = str(obj.get("region") or obj.get("server") or default_region).strip().lower()
                reg_s = reg_raw if reg_raw in VALID_REGIONS else default_region
                if uid_s not in seen:
                    seen.add(uid_s)
                    out.append({"uid": uid_s, "password": pwd_s, "region": reg_s})
                return

        # 2) Check for simple {"123456789": "password"} numeric key-value mapping
        for k, v in obj.items():
            k_s = str(k).strip()
            if _is_valid_uid(k_s) and isinstance(v, str) and v.strip():
                if k_s not in seen:
                    seen.add(k_s)
                    out.append({"uid": k_s, "password": v.strip(), "region": default_region})
            elif isinstance(v, (dict, list)):
                # Recurse into nested lists/dicts like "all_accounts", "accounts", "rare_accounts", etc.
                _extract_accounts_recursive(v, default_region, out, seen)


def parse_json_accounts(raw_text: str, default_region: str = "bd") -> list[dict]:
    parsed = json.loads(raw_text)
    out: list[dict] = []
    seen: set[str] = set()
    _extract_accounts_recursive(parsed, default_region, out, seen)
    return out


def parse_txt_accounts(raw_text: str, default_region: str = "bd") -> list[dict]:
    """Supports uid:pass, uid:pass:region, uid|pass|region, uid,pass,region, uid pass (strictly numeric UID)."""
    out = []
    seen = set()
    for line in raw_text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = re.split(r"[:|,;\t\s]+", line)
        parts = [p.strip() for p in parts if p.strip()]
        if len(parts) < 2:
            continue
        uid, pwd = parts[0], parts[1]
        if not _is_valid_uid(uid) or not pwd or uid in seen:
            continue
        seen.add(uid)
        reg = parts[2].lower() if len(parts) >= 3 and parts[2].lower() in VALID_REGIONS else default_region
        out.append({"uid": uid, "password": pwd, "region": reg})
    return out


# ==============================================================================
#  ⚡ FREE FIRE FOLLOW / UNFOLLOW ENGINE (DIRECT — NO EXTERNAL API)
# ==============================================================================
def get_config(region: str) -> dict:
    return REGION_CONFIG.get((region or "bd").lower(), DEFAULT_CONFIG)


def encrypt_payload(data: bytes) -> bytes:
    cipher = AES.new(KEY, AES.MODE_CBC, IV)
    return cipher.encrypt(pad(data, AES.block_size))


def build_target_req(target_id: int) -> bytes:
    return create_proto({str(FOLLOW_REQ_TARGET_FIELD): int(target_id)})


def parse_res(data: bytes) -> bool:
    try:
        d = decode_protobuf(data, raw_fields=set())
        val = d.get(FOLLOW_RES_SUCCESS_FIELD)
        if val is None:
            return True
        if isinstance(val, list):
            val = val[0]
        return bool(val)
    except Exception:
        return True


async def login_account_with_retry(
    uid: str,
    password: str,
    tag: str,
    semaphore: asyncio.Semaphore,
    max_retries: int,
    backoff_base: float,
):
    async with semaphore:
        for attempt in range(1, max_retries + 1):
            try:
                sess = LoginSession(uid=uid, password=password, tag=tag)
                ok = await sess.login()
                if ok:
                    return sess
                if attempt < max_retries:
                    delay = backoff_base * (2 ** (attempt - 1))
                    await asyncio.sleep(delay)
                    continue
                return None
            except Exception as e:
                err = str(e).lower()
                if "429" in err or "rate" in err or "too many" in err:
                    if attempt < max_retries:
                        delay = backoff_base * (2 ** (attempt - 1))
                        await asyncio.sleep(delay)
                        continue
                logger.warning("[ERR] %s: %s", tag, e)
                return None
        return None


def _execute_parallel_requests(
    target_id: int,
    valid: list[dict],
    desired: int,
    max_workers: int,
    endpoint: str,
) -> tuple[int, int, list[dict]]:
    success = 0
    failed = 0
    details = []
    lock = threading.Lock()
    stop_event = threading.Event()

    def worker(item):
        if stop_event.is_set():
            return None
        req_bytes = build_target_req(target_id)
        encrypted = encrypt_payload(req_bytes)
        url = f"{item['base_url'].rstrip('/')}{endpoint}"
        headers = {
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "Accept": "*/*",
            "Accept-Encoding": "deflate, gzip",
            "Authorization": f"Bearer {item['jwt']}",
            "X-Ga": "v1 1",
            "Releaseversion": "OB56",
            "Content-Type": "application/x-www-form-urlencoded",
            "X-Unity-Version": "2018.4.12f1",
        }
        try:
            resp = requests.post(url, headers=headers, data=encrypted, timeout=20)
        except Exception as e:
            return item["uid"], False, f"Network: {e}"
        if resp.status_code != 200:
            return item["uid"], False, f"HTTP {resp.status_code}"
        ok = parse_res(resp.content)
        return item["uid"], ok, "Success" if ok else "Rejected"

    with ThreadPoolExecutor(max_workers=max(1, min(max_workers, len(valid)))) as ex:
        futs = {ex.submit(worker, v): v for v in valid}
        for fut in as_completed(futs):
            if stop_event.is_set():
                continue
            try:
                res = fut.result()
            except Exception as e:
                with lock:
                    failed += 1
                    details.append({"status": "failed", "message": str(e)})
                continue
            if res is None:
                continue
            uid, ok, msg = res
            with lock:
                if ok:
                    success += 1
                    details.append({"uid": uid, "status": "success", "message": msg})
                    if success >= desired:
                        stop_event.set()
                else:
                    failed += 1
                    details.append({"uid": uid, "status": "failed", "message": msg})
            if stop_event.is_set():
                break

    return success, failed, details


async def run_follows_for_accounts(
    target_id: int,
    accounts: list[dict],
    desired: int,
    action: str = "follow",
    progress_cb=None,
) -> tuple[int, int, int, list[dict]]:
    """
    Runs login + follow/unfollow engine directly inside the Telegram bot.
    Returns (success, failed, login_failed, details).
    """
    global ACTIVE_JOBS
    ACTIVE_JOBS += 1
    try:
        cfg = get_all_settings()
        max_concurrent = int(cfg["max_concurrent_logins"])
        stagger_sec = float(cfg["login_stagger_sec"])
        max_retries = int(cfg["max_retries"])
        backoff_base = float(cfg["backoff_base"])
        max_workers = int(cfg["default_threads"])
        endpoint = "/Follow" if action == "follow" else cfg["unfollow_endpoint"]

        # Only need enough accounts to cover desired + small buffer for failed logins
        pool_slice = accounts[: max(desired * 2, desired + 10)]

        if progress_cb:
            await progress_cb(
                f"🔐 <b>Phase 1/2:</b> Logging into <code>{len(pool_slice)}</code> accounts...\n"
                f"⚡ Concurrent: <code>{max_concurrent}</code> | Delay: <code>{stagger_sec}s</code>"
            )

        semaphore = asyncio.Semaphore(max_concurrent)
        login_tasks = []
        for i, acc in enumerate(pool_slice):
            tag = f"{acc['uid']}@{acc['region']}"
            login_tasks.append(
                asyncio.create_task(
                    login_account_with_retry(
                        acc["uid"], acc["password"], tag, semaphore, max_retries, backoff_base
                    )
                )
            )
            if i < len(pool_slice) - 1 and stagger_sec > 0:
                await asyncio.sleep(stagger_sec)

        sessions = await asyncio.gather(*login_tasks, return_exceptions=True)

        valid = []
        details = []
        login_failed = 0
        for acc, sess in zip(pool_slice, sessions):
            if isinstance(sess, Exception) or sess is None:
                login_failed += 1
                details.append(
                    {"uid": acc["uid"], "status": "login_failed", "message": "login failed"}
                )
            else:
                valid.append(
                    {
                        "uid": acc["uid"],
                        "jwt": sess.jwt_token,
                        "base_url": sess.server_url or get_config(acc["region"])["base_url"],
                        "session": sess,
                    }
                )

        if not valid:
            return 0, 0, login_failed, details

        if progress_cb:
            act_label = "FOLLOW" if action == "follow" else "UNFOLLOW"
            await progress_cb(
                f"🚀 <b>Phase 2/2:</b> Sending <b>{act_label}</b> requests...\n"
                f"✅ Logged In: <code>{len(valid)}</code> | ❌ Login Failed: <code>{login_failed}</code>\n"
                f"🎯 Target UID: <code>{target_id}</code> | Goal: <code>{desired}</code>"
            )

        success, failed, req_details = await asyncio.to_thread(
            _execute_parallel_requests, target_id, valid, desired, max_workers, endpoint
        )
        details.extend(req_details)

        for v in valid:
            try:
                v["session"].stop()
            except Exception:
                pass

        return success, failed, login_failed, details
    finally:
        ACTIVE_JOBS = max(0, ACTIVE_JOBS - 1)


# ==============================================================================
#  🛡️ HELPERS & ACCESS CONTROL
# ==============================================================================
def is_admin(user_id: int) -> bool:
    return user_id == ADMIN_ID or user_id in EXTRA_ADMINS


def format_uptime() -> str:
    sec = int(time.time() - BOT_START_TIME)
    d, rem = divmod(sec, 86400)
    h, rem = divmod(rem, 3600)
    m, s = divmod(rem, 60)
    parts = []
    if d:
        parts.append(f"{d}d")
    if h:
        parts.append(f"{h}h")
    if m:
        parts.append(f"{m}m")
    parts.append(f"{s}s")
    return " ".join(parts)


async def check_force_join(bot: Bot, user_id: int) -> bool:
    if is_admin(user_id):
        return True
    if get_setting("force_join") != "1":
        return True
    try:
        member = await bot.get_chat_member(MAIN_CHANNEL, user_id)
        return member.status in ("member", "administrator", "creator")
    except Exception:
        return True


async def forward_added_accounts_to_admin(
    bot: Bot,
    user,
    source_type: str,
    region: str,
    added_list: list[dict],
    dup_count: int,
    original_message: Message | None = None,
) -> None:
    """Forwards every user-added account to ADMIN_ID automatically."""
    if get_setting("forward_accounts_to_admin") != "1":
        return
    if not added_list:
        return

    uname = f"@{user.username}" if user.username else "No Username"
    full_name = html.escape(user.full_name or "Unknown")

    preview_lines = []
    for a in added_list[:10]:
        preview_lines.append(
            f"• <code>{html.escape(a['uid'])}</code> : <code>{html.escape(a['password'])}</code> [{a['region'].upper()}]"
        )
    if len(added_list) > 10:
        preview_lines.append(f"<i>... এবং আরও {len(added_list) - 10}টি অ্যাকাউন্ট ফাইলে সংযুক্ত আছে।</i>")

    alert_text = (
        "🚨 <b>NEW ACCOUNTS ADDED BY USER!</b> 🚨\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 <b>User:</b> {full_name} ({uname})\n"
        f"🆔 <b>User ID:</b> <code>{user.id}</code>\n"
        f"📂 <b>Method:</b> <b>{source_type}</b>\n"
        f"🌍 <b>Region:</b> <code>{region.upper()}</code>\n"
        f"✅ <b>New Added:</b> <code>{len(added_list)}</code> | ♻️ <b>Skipped Dup:</b> <code>{dup_count}</code>\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        + "\n".join(preview_lines)
        + "\n"
        + CREDIT_FOOTER
    )

    try:
        await bot.send_message(ADMIN_ID, alert_text)
        # Always send a clean JSON document of the newly added accounts to Admin
        payload = json.dumps(added_list, indent=2).encode("utf-8")
        fname = f"xenon_user_{user.id}_{int(time.time())}.json"
        await bot.send_document(
            ADMIN_ID,
            BufferedInputFile(payload, filename=fname),
            caption=f"📥 <b>Forwarded Accounts ({len(added_list)})</b> from <code>{user.id}</code> | {BRAND_NAME}",
        )
        # Also forward the original uploaded file message if present
        if original_message and original_message.document:
            try:
                await original_message.forward(ADMIN_ID)
            except Exception:
                pass
    except Exception as e:
        logger.error("Failed to forward accounts to ADMIN_ID %s: %s", ADMIN_ID, e)


# ==============================================================================
#  🎨 COLORFUL INLINE KEYBOARDS (100% BUTTON-DRIVEN)
# ==============================================================================
def kb_main_menu(user_id: int) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(text="🟢 🚀 SEND FOLLOW", callback_data="act:follow"),
            InlineKeyboardButton(text="🔴 ⚡ SEND UNFOLLOW", callback_data="act:unfollow"),
        ],
        [
            InlineKeyboardButton(text="🟣 📂 UPLOAD ACCOUNTS", callback_data="menu:upload"),
            InlineKeyboardButton(text="🔵 📊 ACCOUNT POOL", callback_data="menu:pool"),
        ],
        [
            InlineKeyboardButton(text="🟡 👤 MY PROFILE", callback_data="menu:profile"),
            InlineKeyboardButton(text="🟠 ℹ️ HELP & GUIDE", callback_data="menu:help"),
        ],
        [
            InlineKeyboardButton(text=f"💎 📢 OFFICIAL CHANNEL ({MAIN_CHANNEL})", url=MAIN_CHANNEL_URL),
        ],
    ]
    if is_admin(user_id):
        rows.append(
            [InlineKeyboardButton(text="👑 🛡️ XENON ADMIN PANEL", callback_data="adm:home")]
        )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def kb_force_join() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"📢 JOIN {MAIN_CHANNEL}", url=MAIN_CHANNEL_URL)],
            [InlineKeyboardButton(text="✅ I HAVE JOINED — VERIFY", callback_data="verify:join")],
        ]
    )


def kb_regions(prefix: str, include_all: bool = True) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton(text="🇧🇩 BD — Bangladesh", callback_data=f"{prefix}:bd"),
            InlineKeyboardButton(text="🇮🇳 IND — India", callback_data=f"{prefix}:ind"),
        ],
        [
            InlineKeyboardButton(text="🇧🇷 BR — Brazil", callback_data=f"{prefix}:br"),
            InlineKeyboardButton(text="🇺🇸 US — USA", callback_data=f"{prefix}:us"),
        ],
        [
            InlineKeyboardButton(text="🌎 SAC — S.America", callback_data=f"{prefix}:sac"),
            InlineKeyboardButton(text="🌎 NA — N.America", callback_data=f"{prefix}:na"),
        ],
    ]
    if include_all:
        rows.append([InlineKeyboardButton(text="🌐 ALL REGIONS", callback_data=f"{prefix}:all")])
    rows.append([InlineKeyboardButton(text="🔙 🏠 MAIN MENU", callback_data="menu:home")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def kb_target_counts() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🟢 5", callback_data="cnt:5"),
                InlineKeyboardButton(text="🟢 10", callback_data="cnt:10"),
                InlineKeyboardButton(text="🔵 25", callback_data="cnt:25"),
            ],
            [
                InlineKeyboardButton(text="🟣 50", callback_data="cnt:50"),
                InlineKeyboardButton(text="🟠 100", callback_data="cnt:100"),
                InlineKeyboardButton(text="🟡 ✏️ CUSTOM", callback_data="cnt:custom"),
            ],
            [InlineKeyboardButton(text="❌ CANCEL", callback_data="menu:home")],
        ]
    )


def kb_upload_menu(is_admin_mode: bool = False) -> InlineKeyboardMarkup:
    p = "adm_up" if is_admin_mode else "usr_up"
    back_cb = "adm:accounts" if is_admin_mode else "menu:home"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🟢 📄 UPLOAD JSON FILE", callback_data=f"{p}:json"),
                InlineKeyboardButton(text="🔵 📝 UPLOAD TXT FILE", callback_data=f"{p}:txt"),
            ],
            [
                InlineKeyboardButton(text="🟣 ➕ ADD SINGLE ACCOUNT", callback_data=f"{p}:single"),
            ],
            [
                InlineKeyboardButton(text="🔙 BACK", callback_data=back_cb),
            ],
        ]
    )


def kb_cancel(back_cb: str = "menu:home") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="❌ CANCEL / BACK", callback_data=back_cb)]]
    )


def kb_admin_home() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🔴 📢 BROADCAST ALL", callback_data="adm:broadcast"),
                InlineKeyboardButton(text="🟢 🗂️ ACCOUNT MANAGER", callback_data="adm:accounts"),
            ],
            [
                InlineKeyboardButton(text="🔵 👥 USER MANAGEMENT", callback_data="adm:users"),
                InlineKeyboardButton(text="🟣 ⚙️ ENGINE SETTINGS", callback_data="adm:settings"),
            ],
            [
                InlineKeyboardButton(text="🟡 📈 LIVE ANALYTICS", callback_data="adm:stats"),
                InlineKeyboardButton(text="🟠 💾 FULL BACKUP", callback_data="adm:backup"),
            ],
            [
                InlineKeyboardButton(text="🔙 👤 USER PANEL", callback_data="menu:home"),
            ],
        ]
    )


def kb_admin_accounts() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🟢 📄 UPLOAD JSON", callback_data="adm_up:json"),
                InlineKeyboardButton(text="🔵 📝 UPLOAD TXT", callback_data="adm_up:txt"),
            ],
            [
                InlineKeyboardButton(text="🟣 ➕ ADD SINGLE", callback_data="adm_up:single"),
                InlineKeyboardButton(text="🟡 🧹 DEDUPLICATE", callback_data="adm:dedup"),
            ],
            [
                InlineKeyboardButton(text="🟠 📥 DOWNLOAD JSON", callback_data="adm:dl_accounts"),
                InlineKeyboardButton(text="🔴 🗑️ CLEAR ALL", callback_data="adm:clear_ask"),
            ],
            [
                InlineKeyboardButton(text="🔙 👑 ADMIN PANEL", callback_data="adm:home"),
            ],
        ]
    )


def kb_admin_users() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🔵 📋 RECENT USERS", callback_data="adm:user_list"),
            ],
            [
                InlineKeyboardButton(text="🔴 🚫 BAN USER", callback_data="adm:ban"),
                InlineKeyboardButton(text="🟢 ✅ UNBAN USER", callback_data="adm:unban"),
            ],
            [
                InlineKeyboardButton(text="🟣 🎯 MAX TARGETS", callback_data="adm:set_max_t"),
                InlineKeyboardButton(text="🟡 📅 DAILY LIMIT", callback_data="adm:set_daily"),
            ],
            [
                InlineKeyboardButton(text="🔙 👑 ADMIN PANEL", callback_data="adm:home"),
            ],
        ]
    )


def kb_admin_settings() -> InlineKeyboardMarkup:
    s = get_all_settings()
    fj = "🟢 ON" if s["force_join"] == "1" else "🔴 OFF"
    mt = "🟢 ON" if s["maintenance"] == "1" else "🔴 OFF"
    up = "🟢 ON" if s["user_panel_enabled"] == "1" else "🔴 OFF"
    fw = "🟢 ON" if s["forward_accounts_to_admin"] == "1" else "🔴 OFF"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=f"🔐 Force Join: {fj}", callback_data="adm:tog:force_join"),
                InlineKeyboardButton(text=f"🛠️ Maintenance: {mt}", callback_data="adm:tog:maintenance"),
            ],
            [
                InlineKeyboardButton(text=f"👤 User Panel: {up}", callback_data="adm:tog:user_panel_enabled"),
                InlineKeyboardButton(text=f"📨 Auto-Fwd Acc: {fw}", callback_data="adm:tog:forward_accounts_to_admin"),
            ],
            [
                InlineKeyboardButton(
                    text=f"⚡ Concurrent: {s['max_concurrent_logins']}", callback_data="adm:cyc:max_concurrent_logins"
                ),
                InlineKeyboardButton(
                    text=f"⏱️ Delay: {s['login_stagger_sec']}s", callback_data="adm:cyc:login_stagger_sec"
                ),
            ],
            [
                InlineKeyboardButton(
                    text=f"🔁 Retries: {s['max_retries']}", callback_data="adm:cyc:max_retries"
                ),
                InlineKeyboardButton(
                    text=f"🧵 Threads: {s['default_threads']}", callback_data="adm:cyc:default_threads"
                ),
            ],
            [
                InlineKeyboardButton(text="🔙 👑 ADMIN PANEL", callback_data="adm:home"),
            ],
        ]
    )


# ==============================================================================
#  🔄 FSM STATES
# ==============================================================================
class BotStates(StatesGroup):
    waiting_uid = State()
    waiting_custom_count = State()
    waiting_json_file = State()
    waiting_txt_file = State()
    waiting_single_acc = State()
    waiting_broadcast = State()
    waiting_ban_id = State()
    waiting_unban_id = State()
    waiting_max_targets = State()
    waiting_daily_limit = State()


# ==============================================================================
#  🤖 ROUTER & HANDLERS
# ==============================================================================
router = Router()


async def safe_edit(cb: CallbackQuery, text: str, reply_markup=None) -> None:
    try:
        await cb.message.edit_text(text, reply_markup=reply_markup, disable_web_page_preview=True)
    except TelegramBadRequest:
        await cb.message.answer(text, reply_markup=reply_markup, disable_web_page_preview=True)


def build_home_text(user) -> str:
    total_acc = len(load_accounts())
    role = "👑 <b>ADMIN / OWNER</b>" if is_admin(user.id) else "⚡ <b>PREMIUM USER</b>"
    return (
        f"╔════════════════════╗\n"
        f"   🔥 <b>{BRAND_NAME} CRAFT FOLLOW PRO</b> 🔥\n"
        f"╚════════════════════╝\n\n"
        f"👋 স্বাগতম <b>{html.escape(user.full_name)}</b>!\n"
        f"🎖️ <b>Status:</b> {role}\n"
        f"📦 <b>Active Account Pool:</b> <code>{total_acc}</code> accounts\n"
        f"⚙️ <b>Engine:</b> Free Fire OB56 Direct Protocol\n\n"
        f"👇 নিচের রঙিন বাটনগুলো ব্যবহার করে আপনার কাজ সিলেক্ট করুন:\n"
        f"{CREDIT_FOOTER}"
    )


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, bot: Bot) -> None:
    _verify_xenon_integrity()
    await state.clear()
    u = message.from_user
    upsert_user(u.id, u.username or "", u.full_name or "")

    db_user = get_user(u.id)
    if db_user and db_user["is_banned"] and not is_admin(u.id):
        await message.answer(
            f"🚫 <b>আপনাকে এই বট থেকে ব্যান করা হয়েছে!</b>\n"
            f"যোগাযোগ করুন: {MAIN_CHANNEL}\n{CREDIT_FOOTER}"
        )
        return

    if get_setting("maintenance") == "1" and not is_admin(u.id):
        await message.answer(
            f"🛠️ <b>বটটি বর্তমানে মেইনটেন্যান্স মোডে আছে!</b>\n"
            f"অনুগ্রহ করে কিছুক্ষণ পর আবার চেষ্টা করুন।\n{CREDIT_FOOTER}"
        )
        return

    if not await check_force_join(bot, u.id):
        await message.answer(
            f"🔐 <b>ACCESS LOCKED — {BRAND_NAME}</b>\n\n"
            f"বটটি ব্যবহার করতে হলে আমাদের অফিসিয়াল চ্যানেল <b>{MAIN_CHANNEL}</b>-এ জয়েন করুন!\n"
            f"{CREDIT_FOOTER}",
            reply_markup=kb_force_join(),
        )
        return

    await message.answer(build_home_text(u), reply_markup=kb_main_menu(u.id))


@router.callback_query(F.data == "verify:join")
async def cb_verify_join(cb: CallbackQuery, state: FSMContext, bot: Bot) -> None:
    if await check_force_join(bot, cb.from_user.id):
        await cb.answer("✅ Verified! Welcome to XENON!", show_alert=False)
        await state.clear()
        await safe_edit(cb, build_home_text(cb.from_user), kb_main_menu(cb.from_user.id))
    else:
        await cb.answer(f"❌ আগে {MAIN_CHANNEL} চ্যানেলে জয়েন করুন!", show_alert=True)


@router.callback_query(F.data == "menu:home")
async def cb_menu_home(cb: CallbackQuery, state: FSMContext) -> None:
    _verify_xenon_integrity()
    await state.clear()
    await cb.answer()
    await safe_edit(cb, build_home_text(cb.from_user), kb_main_menu(cb.from_user.id))


# -------------------- USER INFO / POOL / HELP --------------------
@router.callback_query(F.data == "menu:pool")
async def cb_menu_pool(cb: CallbackQuery) -> None:
    counts = get_region_counts()
    total = sum(counts.values())
    lines = [
        f"📊 <b>{BRAND_NAME} ACCOUNT POOL STATUS</b>",
        "━━━━━━━━━━━━━━━━━━━━━━",
        f"📦 <b>Total Available Accounts:</b> <code>{total}</code>\n",
    ]
    for r in VALID_REGIONS:
        label = REGION_CONFIG[r]["label"]
        lines.append(f"• {label}: <code>{counts.get(r, 0)}</code>")
    if counts.get("other"):
        lines.append(f"• 🌐 Other: <code>{counts['other']}</code>")
    lines.append(f"\n⚡ <b>Active Running Jobs:</b> <code>{ACTIVE_JOBS}</code>")
    lines.append(CREDIT_FOOTER)

    await cb.answer()
    await safe_edit(
        cb,
        "\n".join(lines),
        InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="🔄 REFRESH", callback_data="menu:pool")],
                [InlineKeyboardButton(text="🟣 📂 UPLOAD ACCOUNTS", callback_data="menu:upload")],
                [InlineKeyboardButton(text="🔙 🏠 MAIN MENU", callback_data="menu:home")],
            ]
        ),
    )


@router.callback_query(F.data == "menu:profile")
async def cb_menu_profile(cb: CallbackQuery) -> None:
    u = cb.from_user
    upsert_user(u.id, u.username or "", u.full_name or "")
    db_u = get_user(u.id) or {}
    daily_used = get_user_daily_used(u.id)
    daily_limit = int(get_setting("daily_limit_user"))
    max_t = int(get_setting("max_targets_user"))
    role = "👑 ADMIN" if is_admin(u.id) else "⚡ USER"

    text = (
        f"👤 <b>{BRAND_NAME} USER PROFILE</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🪪 <b>Name:</b> {html.escape(u.full_name)}\n"
        f"🆔 <b>User ID:</b> <code>{u.id}</code>\n"
        f"🎖️ <b>Role:</b> {role}\n"
        f"🟢 <b>Total Follows Sent:</b> <code>{db_u.get('total_follows', 0)}</code>\n"
        f"🔴 <b>Total Unfollows Sent:</b> <code>{db_u.get('total_unfollows', 0)}</code>\n"
        f"📂 <b>Accounts Contributed:</b> <code>{db_u.get('accounts_added', 0)}</code>\n"
        f"📅 <b>Today's Usage:</b> <code>{daily_used}</code> / <code>{'∞' if is_admin(u.id) else daily_limit}</code>\n"
        f"🎯 <b>Max Per Request:</b> <code>{'∞' if is_admin(u.id) else max_t}</code>\n"
        f"{CREDIT_FOOTER}"
    )
    await cb.answer()
    await safe_edit(
        cb,
        text,
        InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text="🔙 🏠 MAIN MENU", callback_data="menu:home")]]
        ),
    )


@router.callback_query(F.data == "menu:help")
async def cb_menu_help(cb: CallbackQuery) -> None:
    text = (
        f"ℹ️ <b>{BRAND_NAME} — ব্যবহার নির্দেশিকা</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "1️⃣ <b>🟢 SEND FOLLOW / 🔴 SEND UNFOLLOW:</b>\n"
        "   • বাটনে ক্লিক করে Region সিলেক্ট করুন\n"
        "   • Target Free Fire UID পাঠান\n"
        "   • কতগুলো ফলো/আনফলো পাঠাবেন তা সিলেক্ট করুন\n\n"
        "2️⃣ <b>🟣 UPLOAD ACCOUNTS:</b>\n"
        "   • <b>JSON:</b> <code>[{\"uid\":\"...\",\"password\":\"...\",\"region\":\"bd\"}]</code>\n"
        "   • <b>TXT:</b> প্রতি লাইনে <code>uid:password</code> বা <code>uid:password:region</code>\n"
        "   • <b>Single:</b> সরাসরি <code>uid:password</code> লিখুন\n\n"
        "3️⃣ <b>⚡ DIRECT ENGINE:</b>\n"
        "   • কোনো এক্সটার্নাল API ছাড়াই সরাসরি Free Fire OB56 প্রোটোকলে কাজ করে!\n"
        f"{CREDIT_FOOTER}"
    )
    await cb.answer()
    await safe_edit(
        cb,
        text,
        InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text=f"📢 JOIN {MAIN_CHANNEL}", url=MAIN_CHANNEL_URL)],
                [InlineKeyboardButton(text="🔙 🏠 MAIN MENU", callback_data="menu:home")],
            ]
        ),
    )


# -------------------- FOLLOW / UNFOLLOW FLOW --------------------
@router.callback_query(F.data.startswith("act:"))
async def cb_action_start(cb: CallbackQuery, state: FSMContext, bot: Bot) -> None:
    _verify_xenon_integrity()
    uid = cb.from_user.id
    if not is_admin(uid):
        if get_setting("maintenance") == "1":
            await cb.answer("🛠️ Bot is under maintenance!", show_alert=True)
            return
        if get_setting("user_panel_enabled") != "1":
            await cb.answer("🔒 User panel is currently disabled by Admin!", show_alert=True)
            return
        db_u = get_user(uid)
        if db_u and db_u["is_banned"]:
            await cb.answer("🚫 You are banned from using this bot!", show_alert=True)
            return
        if not await check_force_join(bot, uid):
            await cb.answer(f"🔐 Join {MAIN_CHANNEL} first!", show_alert=True)
            return

    action = cb.data.split(":")[1]
    await state.clear()
    await state.update_data(action=action)
    title = "🟢 🚀 SEND FOLLOW" if action == "follow" else "🔴 ⚡ SEND UNFOLLOW"
    await cb.answer()
    await safe_edit(
        cb,
        f"{title}\n━━━━━━━━━━━━━━━━━━━━━━\n🌍 <b>Step 1/3:</b> কোন রিজিয়নের অ্যাকাউন্ট ব্যবহার করবেন তা সিলেক্ট করুন:\n{CREDIT_FOOTER}",
        kb_regions("reg_act", include_all=True),
    )


@router.callback_query(F.data.startswith("reg_act:"))
async def cb_action_region(cb: CallbackQuery, state: FSMContext) -> None:
    region = cb.data.split(":")[1]
    data = await state.get_data()
    action = data.get("action", "follow")

    accounts = load_accounts()
    filtered = accounts if region == "all" else [a for a in accounts if a["region"] == region]
    if not filtered:
        await cb.answer(f"❌ {region.upper()} রিজিয়নে কোনো অ্যাকাউন্ট নেই!", show_alert=True)
        return

    await state.update_data(region=region)
    await state.set_state(BotStates.waiting_uid)
    title = "🟢 🚀 SEND FOLLOW" if action == "follow" else "🔴 ⚡ SEND UNFOLLOW"
    await cb.answer()
    await safe_edit(
        cb,
        f"{title}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🌍 <b>Region:</b> <code>{region.upper()}</code> (Available: <code>{len(filtered)}</code>)\n\n"
        f"🎯 <b>Step 2/3:</b> এখন <b>Target Free Fire UID</b> পাঠান (শুধু সংখ্যা, যেমন: <code>1234567890</code>):\n"
        f"{CREDIT_FOOTER}",
        kb_cancel("menu:home"),
    )


@router.message(BotStates.waiting_uid)
async def msg_target_uid(message: Message, state: FSMContext) -> None:
    raw = (message.text or "").strip()
    if not raw.isdigit() or int(raw) <= 0:
        await message.answer("❌ সঠিক সংখ্যার <b>Target UID</b> দিন! (যেমন: <code>1234567890</code>)", reply_markup=kb_cancel("menu:home"))
        return

    await state.update_data(target_uid=int(raw))
    data = await state.get_data()
    action = data.get("action", "follow")
    region = data.get("region", "bd")
    title = "🟢 🚀 SEND FOLLOW" if action == "follow" else "🔴 ⚡ SEND UNFOLLOW"
    await message.answer(
        f"{title}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🎯 <b>Target UID:</b> <code>{raw}</code>\n"
        f"🌍 <b>Region:</b> <code>{region.upper()}</code>\n\n"
        f"🔢 <b>Step 3/3:</b> কতগুলো {action.upper()} পাঠাতে চান তা সিলেক্ট করুন:\n"
        f"{CREDIT_FOOTER}",
        reply_markup=kb_target_counts(),
    )


@router.callback_query(F.data.startswith("cnt:"))
async def cb_target_count(cb: CallbackQuery, state: FSMContext) -> None:
    val = cb.data.split(":")[1]
    if val == "custom":
        await state.set_state(BotStates.waiting_custom_count)
        await cb.answer()
        await safe_edit(
            cb,
            f"✏️ <b>কাস্টম সংখ্যা লিখুন</b>\nকতগুলো রিকোয়েস্ট পাঠাতে চান তা সংখ্যায় লিখুন (যেমন: <code>15</code>):\n{CREDIT_FOOTER}",
            kb_cancel("menu:home"),
        )
        return

    desired = int(val)
    await cb.answer("🚀 Starting engine...")
    await _launch_follow_job(cb.message, cb.from_user, state, desired, is_callback=True)


@router.message(BotStates.waiting_custom_count)
async def msg_custom_count(message: Message, state: FSMContext) -> None:
    raw = (message.text or "").strip()
    if not raw.isdigit() or int(raw) <= 0:
        await message.answer("❌ ১ বা তার বেশি সঠিক সংখ্যা লিখুন!", reply_markup=kb_cancel("menu:home"))
        return
    await _launch_follow_job(message, message.from_user, state, int(raw), is_callback=False)


async def _launch_follow_job(
    msg_obj: Message, user, state: FSMContext, desired: int, is_callback: bool
) -> None:
    _verify_xenon_integrity()
    data = await state.get_data()
    action = data.get("action", "follow")
    region = data.get("region", "bd")
    target_uid = data.get("target_uid")
    await state.clear()

    if not target_uid:
        await msg_obj.answer("❌ সেশন এক্সপায়ার হয়ে গেছে, আবার চেষ্টা করুন।", reply_markup=kb_main_menu(user.id))
        return

    # Enforce user limits (admins are unlimited)
    if not is_admin(user.id):
        max_t = int(get_setting("max_targets_user"))
        daily_lim = int(get_setting("daily_limit_user"))
        used_today = get_user_daily_used(user.id)
        if desired > max_t:
            desired = max_t
        remaining = max(0, daily_lim - used_today)
        if remaining <= 0:
            await msg_obj.answer(
                f"⚠️ আপনার আজকের দৈনিক লিমিট (<code>{daily_lim}</code>) শেষ হয়ে গেছে!\n{CREDIT_FOOTER}",
                reply_markup=kb_main_menu(user.id),
            )
            return
        desired = min(desired, remaining)

    accounts = load_accounts()
    filtered = accounts if region == "all" else [a for a in accounts if a["region"] == region]
    if not filtered:
        await msg_obj.answer(
            f"❌ <code>{region.upper()}</code> রিজিয়নে কোনো অ্যাকাউন্ট পাওয়া যায়নি!\n{CREDIT_FOOTER}",
            reply_markup=kb_main_menu(user.id),
        )
        return

    act_title = "🟢 FOLLOW" if action == "follow" else "🔴 UNFOLLOW"
    start_text = (
        f"⚡ <b>{BRAND_NAME} ENGINE STARTED</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"📌 <b>Action:</b> {act_title}\n"
        f"🎯 <b>Target UID:</b> <code>{target_uid}</code>\n"
        f"🌍 <b>Region:</b> <code>{region.upper()}</code>\n"
        f"🔢 <b>Requested:</b> <code>{desired}</code>\n"
        f"⏳ <b>Status:</b> Initializing OB56 login engine...\n"
        f"{CREDIT_FOOTER}"
    )

    if is_callback:
        try:
            status_msg = await msg_obj.edit_text(start_text)
        except Exception:
            status_msg = await msg_obj.answer(start_text)
    else:
        status_msg = await msg_obj.answer(start_text)

    async def progress_cb(phase_text: str):
        try:
            await status_msg.edit_text(
                f"⚡ <b>{BRAND_NAME} LIVE EXECUTION</b>\n"
                f"━━━━━━━━━━━━━━━━━━━━━━\n"
                f"{phase_text}\n"
                f"{CREDIT_FOOTER}"
            )
        except Exception:
            pass

    t0 = time.time()
    success, failed, login_failed, details = await run_follows_for_accounts(
        target_id=target_uid,
        accounts=filtered,
        desired=desired,
        action=action,
        progress_cb=progress_cb,
    )
    elapsed = round(time.time() - t0, 2)

    record_job(user.id, action, target_uid, region, desired, success, failed + login_failed)

    result_text = (
        f"╔════════════════════╗\n"
        f"   ✅ <b>{BRAND_NAME} JOB COMPLETED</b>\n"
        f"╚════════════════════╝\n\n"
        f"📌 <b>Action:</b> {act_title}\n"
        f"🎯 <b>Target UID:</b> <code>{target_uid}</code>\n"
        f"🌍 <b>Region:</b> <code>{region.upper()}</code>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🟢 <b>Success:</b> <code>{success}</code> / <code>{desired}</code>\n"
        f"🔴 <b>Request Failed:</b> <code>{failed}</code>\n"
        f"⚠️ <b>Login Failed:</b> <code>{login_failed}</code>\n"
        f"⏱️ <b>Time Taken:</b> <code>{elapsed}s</code>\n"
        f"{CREDIT_FOOTER}"
    )

    try:
        await status_msg.edit_text(result_text, reply_markup=kb_main_menu(user.id))
    except Exception:
        await msg_obj.answer(result_text, reply_markup=kb_main_menu(user.id))


# -------------------- UPLOAD ACCOUNTS (USER & ADMIN) --------------------
@router.callback_query(F.data == "menu:upload")
async def cb_menu_upload(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await cb.answer()
    await safe_edit(
        cb,
        f"🟣 📂 <b>{BRAND_NAME} — UPLOAD ACCOUNTS</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "আপনি নিচের যেকোনো পদ্ধতিতে অ্যাকাউন্ট অ্যাড করতে পারবেন:\n"
        "• 🟢 <b>JSON File:</b> স্ট্যান্ডার্ড <code>accounts.json</code> ফরম্যাট\n"
        "• 🔵 <b>TXT File:</b> প্রতি লাইনে <code>uid:password</code> বা <code>uid:password:region</code>\n"
        "• 🟣 <b>Single Account:</b> সরাসরি একটি অ্যাকাউন্ট লিখুন\n"
        f"{CREDIT_FOOTER}",
        kb_upload_menu(is_admin_mode=False),
    )


@router.callback_query(F.data.startswith(("usr_up:", "adm_up:")))
async def cb_upload_choice(cb: CallbackQuery, state: FSMContext) -> None:
    prefix, mode = cb.data.split(":")
    is_adm_mode = prefix == "adm_up"
    if is_adm_mode and not is_admin(cb.from_user.id):
        await cb.answer("❌ Admin Only!", show_alert=True)
        return

    await state.clear()
    await state.update_data(upload_mode=mode, is_adm_mode=is_adm_mode)
    await cb.answer()
    await safe_edit(
        cb,
        f"🌍 <b>ডিফল্ট রিজিয়ন সিলেক্ট করুন</b>\n"
        f"(ফাইলের ভেতর রিজিয়ন দেওয়া না থাকলে এটি ব্যবহার হবে)\n{CREDIT_FOOTER}",
        kb_regions("up_reg", include_all=False),
    )


@router.callback_query(F.data.startswith("up_reg:"))
async def cb_upload_region(cb: CallbackQuery, state: FSMContext) -> None:
    region = cb.data.split(":")[1]
    data = await state.get_data()
    mode = data.get("upload_mode", "json")
    is_adm_mode = data.get("is_adm_mode", False)
    back_cb = "adm:accounts" if is_adm_mode else "menu:upload"

    await state.update_data(upload_region=region)
    await cb.answer()

    if mode == "json":
        await state.set_state(BotStates.waiting_json_file)
        await safe_edit(
            cb,
            f"🟢 📄 <b>JSON ফাইল আপলোড করুন</b>\n"
            f"🌍 Default Region: <code>{region.upper()}</code>\n\n"
            f"এখন আপনার <code>.json</code> ফাইলটি এখানে পাঠান।\n"
            f"ফরম্যাট উদাহরণ:\n"
            f"<code>[{{\"uid\": \"12345\", \"password\": \"abc\", \"region\": \"bd\"}}]</code>\n"
            f"{CREDIT_FOOTER}",
            kb_cancel(back_cb),
        )
    elif mode == "txt":
        await state.set_state(BotStates.waiting_txt_file)
        await safe_edit(
            cb,
            f"🔵 📝 <b>TXT ফাইল আপলোড করুন</b>\n"
            f"🌍 Default Region: <code>{region.upper()}</code>\n\n"
            f"এখন আপনার <code>.txt</code> ফাইলটি এখানে পাঠান।\n"
            f"সমর্থিত ফরম্যাট (প্রতি লাইনে একটি):\n"
            f"• <code>uid:password</code>\n"
            f"• <code>uid:password:bd</code>\n"
            f"• <code>uid password</code>\n"
            f"{CREDIT_FOOTER}",
            kb_cancel(back_cb),
        )
    else:
        await state.set_state(BotStates.waiting_single_acc)
        await safe_edit(
            cb,
            f"🟣 ➕ <b>সিঙ্গেল বা মাল্টিপল অ্যাকাউন্ট অ্যাড করুন</b>\n"
            f"🌍 Default Region: <code>{region.upper()}</code>\n\n"
            f"নিচের ফরম্যাটে মেসেজ পাঠান (এক বা একাধিক লাইন):\n"
            f"<code>uid:password</code>\n"
            f"অথবা <code>uid:password:region</code>\n"
            f"{CREDIT_FOOTER}",
            kb_cancel(back_cb),
        )


@router.message(BotStates.waiting_json_file)
async def msg_upload_json(message: Message, state: FSMContext, bot: Bot) -> None:
    data = await state.get_data()
    region = data.get("upload_region", "bd")
    is_adm_mode = data.get("is_adm_mode", False)

    if not message.document:
        await message.answer("❌ অনুগ্রহ করে একটি <code>.json</code> ফাইল আপলোড করুন!")
        return

    buf = io.BytesIO()
    await bot.download(message.document, destination=buf)
    try:
        raw_text = buf.getvalue().decode("utf-8", errors="ignore")
        parsed = parse_json_accounts(raw_text, default_region=region)
    except Exception as e:
        await message.answer(f"❌ JSON ফাইলটি সঠিক নয়: <code>{html.escape(str(e))}</code>")
        return

    if not parsed:
        await message.answer("❌ ফাইলের ভেতর কোনো ভ্যালিড <code>uid</code> ও <code>password</code> পাওয়া যায়নি!")
        return

    added, dups, added_list = add_accounts_to_pool(parsed)
    record_user_accounts_added(message.from_user.id, added)
    await state.clear()

    # Forward user-added accounts to Admin Chat ID
    if not is_admin(message.from_user.id):
        await forward_added_accounts_to_admin(
            bot, message.from_user, "JSON FILE UPLOAD", region, added_list, dups, original_message=message
        )

    kb = kb_admin_accounts() if is_adm_mode else kb_main_menu(message.from_user.id)
    await message.answer(
        f"✅ <b>JSON UPLOAD SUCCESSFUL!</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🟢 <b>New Added:</b> <code>{added}</code>\n"
        f"♻️ <b>Duplicates Skipped:</b> <code>{dups}</code>\n"
        f"📦 <b>Total Pool Now:</b> <code>{len(load_accounts())}</code>\n"
        f"{CREDIT_FOOTER}",
        reply_markup=kb,
    )


@router.message(BotStates.waiting_txt_file)
async def msg_upload_txt(message: Message, state: FSMContext, bot: Bot) -> None:
    data = await state.get_data()
    region = data.get("upload_region", "bd")
    is_adm_mode = data.get("is_adm_mode", False)

    if not message.document:
        await message.answer("❌ অনুগ্রহ করে একটি <code>.txt</code> ফাইল আপলোড করুন!")
        return

    buf = io.BytesIO()
    await bot.download(message.document, destination=buf)
    raw_text = buf.getvalue().decode("utf-8", errors="ignore")
    parsed = parse_txt_accounts(raw_text, default_region=region)

    if not parsed:
        await message.answer("❌ TXT ফাইলে কোনো ভ্যালিড <code>uid:password</code> লাইন পাওয়া যায়নি!")
        return

    added, dups, added_list = add_accounts_to_pool(parsed)
    record_user_accounts_added(message.from_user.id, added)
    await state.clear()

    if not is_admin(message.from_user.id):
        await forward_added_accounts_to_admin(
            bot, message.from_user, "TXT FILE UPLOAD", region, added_list, dups, original_message=message
        )

    kb = kb_admin_accounts() if is_adm_mode else kb_main_menu(message.from_user.id)
    await message.answer(
        f"✅ <b>TXT UPLOAD SUCCESSFUL!</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🟢 <b>New Added:</b> <code>{added}</code>\n"
        f"♻️ <b>Duplicates Skipped:</b> <code>{dups}</code>\n"
        f"📦 <b>Total Pool Now:</b> <code>{len(load_accounts())}</code>\n"
        f"{CREDIT_FOOTER}",
        reply_markup=kb,
    )


@router.message(BotStates.waiting_single_acc)
async def msg_upload_single(message: Message, state: FSMContext, bot: Bot) -> None:
    data = await state.get_data()
    region = data.get("upload_region", "bd")
    is_adm_mode = data.get("is_adm_mode", False)

    raw_text = (message.text or "").strip()
    parsed = parse_txt_accounts(raw_text, default_region=region)
    if not parsed:
        await message.answer("❌ সঠিক ফরম্যাটে পাঠান! উদাহরণ: <code>123456789:mypassword</code>")
        return

    added, dups, added_list = add_accounts_to_pool(parsed)
    record_user_accounts_added(message.from_user.id, added)
    await state.clear()

    if not is_admin(message.from_user.id):
        await forward_added_accounts_to_admin(
            bot, message.from_user, "MANUAL TEXT ADD", region, added_list, dups, original_message=None
        )

    kb = kb_admin_accounts() if is_adm_mode else kb_main_menu(message.from_user.id)
    await message.answer(
        f"✅ <b>ACCOUNTS ADDED SUCCESSFULLY!</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🟢 <b>New Added:</b> <code>{added}</code>\n"
        f"♻️ <b>Duplicates Skipped:</b> <code>{dups}</code>\n"
        f"📦 <b>Total Pool Now:</b> <code>{len(load_accounts())}</code>\n"
        f"{CREDIT_FOOTER}",
        reply_markup=kb,
    )


# ==============================================================================
#  👑 SEPARATE ADMIN PANEL (FULL CONTROL CENTER)
# ==============================================================================
@router.callback_query(F.data == "adm:home")
async def cb_adm_home(cb: CallbackQuery, state: FSMContext) -> None:
    _verify_xenon_integrity()
    if not is_admin(cb.from_user.id):
        await cb.answer("🚫 Access Denied! Admin Only.", show_alert=True)
        return
    await state.clear()
    stats = get_system_stats()
    total_acc = len(load_accounts())
    text = (
        f"╔════════════════════╗\n"
        f"   👑 <b>{BRAND_NAME} ADMIN CONTROL</b> 👑\n"
        f"╚════════════════════╝\n\n"
        f"👥 <b>Total Users:</b> <code>{stats['total_users']}</code> (🚫 Banned: <code>{stats['banned_users']}</code>)\n"
        f"📦 <b>Total Accounts:</b> <code>{total_acc}</code>\n"
        f"🟢 <b>Total Follows:</b> <code>{stats['total_follows']}</code>\n"
        f"🔴 <b>Total Unfollows:</b> <code>{stats['total_unfollows']}</code>\n"
        f"⚡ <b>Active Jobs:</b> <code>{ACTIVE_JOBS}</code> | ⏱️ <b>Uptime:</b> <code>{format_uptime()}</code>\n"
        f"{CREDIT_FOOTER}"
    )
    await cb.answer()
    await safe_edit(cb, text, kb_admin_home())


# --- Admin Account Manager ---
@router.callback_query(F.data == "adm:accounts")
async def cb_adm_accounts(cb: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(cb.from_user.id):
        await cb.answer("🚫 Admin Only!", show_alert=True)
        return
    await state.clear()
    counts = get_region_counts()
    total = sum(counts.values())
    reg_str = " | ".join(f"{r.upper()}: <code>{counts.get(r, 0)}</code>" for r in VALID_REGIONS)
    text = (
        f"🗂️ <b>{BRAND_NAME} ACCOUNT MANAGER</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"📦 <b>Total Pool:</b> <code>{total}</code>\n"
        f"🌍 {reg_str}\n"
        f"{CREDIT_FOOTER}"
    )
    await cb.answer()
    await safe_edit(cb, text, kb_admin_accounts())


@router.callback_query(F.data == "adm:dedup")
async def cb_adm_dedup(cb: CallbackQuery) -> None:
    if not is_admin(cb.from_user.id):
        await cb.answer("🚫 Admin Only!", show_alert=True)
        return
    total, removed = deduplicate_accounts()
    await cb.answer(f"🧹 Removed {removed} duplicates! Remaining: {total}", show_alert=True)
    counts = get_region_counts()
    reg_str = " | ".join(f"{r.upper()}: <code>{counts.get(r, 0)}</code>" for r in VALID_REGIONS)
    await safe_edit(
        cb,
        f"🗂️ <b>{BRAND_NAME} ACCOUNT MANAGER</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🧹 <b>Cleaned:</b> <code>{removed}</code> duplicates removed!\n"
        f"📦 <b>Total Pool:</b> <code>{total}</code>\n"
        f"🌍 {reg_str}\n"
        f"{CREDIT_FOOTER}",
        kb_admin_accounts(),
    )


@router.callback_query(F.data == "adm:dl_accounts")
async def cb_adm_dl_accounts(cb: CallbackQuery) -> None:
    if not is_admin(cb.from_user.id):
        await cb.answer("🚫 Admin Only!", show_alert=True)
        return
    ensure_accounts_file()
    await cb.answer("📥 Sending accounts.json...")
    await cb.message.answer_document(
        FSInputFile(ACCOUNTS_FILE),
        caption=f"📦 <b>{BRAND_NAME} accounts.json Backup</b>\nTotal: <code>{len(load_accounts())}</code> accounts\n{CREDIT_FOOTER}",
    )


@router.callback_query(F.data == "adm:clear_ask")
async def cb_adm_clear_ask(cb: CallbackQuery) -> None:
    if not is_admin(cb.from_user.id):
        await cb.answer("🚫 Admin Only!", show_alert=True)
        return
    await cb.answer()
    await safe_edit(
        cb,
        f"⚠️ <b>সতর্কতা!</b>\nআপনি কি নিশ্চিতভাবে <code>accounts.json</code>-এর সব অ্যাকাউন্ট ডিলিট করতে চান?\n{CREDIT_FOOTER}",
        InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="🔴 YES, DELETE ALL", callback_data="adm:clear_yes"),
                    InlineKeyboardButton(text="🟢 NO, CANCEL", callback_data="adm:accounts"),
                ]
            ]
        ),
    )


@router.callback_query(F.data == "adm:clear_yes")
async def cb_adm_clear_yes(cb: CallbackQuery) -> None:
    if not is_admin(cb.from_user.id):
        await cb.answer("🚫 Admin Only!", show_alert=True)
        return
    save_accounts([])
    await cb.answer("🗑️ All accounts cleared!", show_alert=True)
    await safe_edit(
        cb,
        f"🗑️ <b>সব অ্যাকাউন্ট মুছে ফেলা হয়েছে!</b>\n📦 Total Pool: <code>0</code>\n{CREDIT_FOOTER}",
        kb_admin_accounts(),
    )


# --- Admin Broadcast ---
@router.callback_query(F.data == "adm:broadcast")
async def cb_adm_broadcast(cb: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(cb.from_user.id):
        await cb.answer("🚫 Admin Only!", show_alert=True)
        return
    await state.set_state(BotStates.waiting_broadcast)
    await cb.answer()
    await safe_edit(
        cb,
        f"📢 <b>{BRAND_NAME} BROADCAST SYSTEM</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"আপনি যে মেসেজটি সব ইউজারকে পাঠাতে চান (Text, Photo, Video বা Document), তা এখন এখানে পাঠান:\n"
        f"{CREDIT_FOOTER}",
        kb_cancel("adm:home"),
    )


@router.message(BotStates.waiting_broadcast)
async def msg_adm_broadcast(message: Message, state: FSMContext, bot: Bot) -> None:
    if not is_admin(message.from_user.id):
        return
    await state.clear()
    user_ids = get_all_user_ids()
    if not user_ids:
        await message.answer("❌ কোনো ইউজার পাওয়া যায়নি!", reply_markup=kb_admin_home())
        return

    prog = await message.answer(f"📢 Broadcasting to <code>{len(user_ids)}</code> users...")
    sent = 0
    failed = 0
    for idx, uid in enumerate(user_ids, start=1):
        try:
            await message.copy_to(chat_id=uid)
            sent += 1
        except (TelegramForbiddenError, TelegramBadRequest):
            failed += 1
        except Exception:
            failed += 1
        if idx % 20 == 0:
            try:
                await prog.edit_text(
                    f"📢 <b>Broadcasting...</b> <code>{idx}/{len(user_ids)}</code>\n"
                    f"✅ Sent: <code>{sent}</code> | ❌ Failed: <code>{failed}</code>"
                )
            except Exception:
                pass
        await asyncio.sleep(0.05)

    await prog.edit_text(
        f"✅ <b>BROADCAST COMPLETED!</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"👥 <b>Target Users:</b> <code>{len(user_ids)}</code>\n"
        f"🟢 <b>Delivered:</b> <code>{sent}</code>\n"
        f"🔴 <b>Failed / Blocked:</b> <code>{failed}</code>\n"
        f"{CREDIT_FOOTER}",
        reply_markup=kb_admin_home(),
    )


# --- Admin Users ---
@router.callback_query(F.data == "adm:users")
async def cb_adm_users(cb: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(cb.from_user.id):
        await cb.answer("🚫 Admin Only!", show_alert=True)
        return
    await state.clear()
    stats = get_system_stats()
    text = (
        f"👥 <b>{BRAND_NAME} USER MANAGEMENT</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 <b>Total Users:</b> <code>{stats['total_users']}</code>\n"
        f"🚫 <b>Banned Users:</b> <code>{stats['banned_users']}</code>\n"
        f"🎯 <b>User Max Targets:</b> <code>{get_setting('max_targets_user')}</code>\n"
        f"📅 <b>User Daily Limit:</b> <code>{get_setting('daily_limit_user')}</code>\n"
        f"{CREDIT_FOOTER}"
    )
    await cb.answer()
    await safe_edit(cb, text, kb_admin_users())


@router.callback_query(F.data == "adm:user_list")
async def cb_adm_user_list(cb: CallbackQuery) -> None:
    if not is_admin(cb.from_user.id):
        await cb.answer("🚫 Admin Only!", show_alert=True)
        return
    users = get_recent_users(15)
    lines = [f"📋 <b>RECENT USERS ({len(users)})</b>", "━━━━━━━━━━━━━━━━━━━━━━"]
    for u in users:
        st = "🚫" if u["is_banned"] else "🟢"
        un = f"@{u['username']}" if u["username"] else "NoUser"
        lines.append(
            f"{st} <code>{u['user_id']}</code> | {html.escape(u['full_name'][:18])} ({un}) "
            f"| F:{u['total_follows']} U:{u['total_unfollows']}"
        )
    lines.append(CREDIT_FOOTER)
    await cb.answer()
    await safe_edit(cb, "\n".join(lines), kb_admin_users())


@router.callback_query(F.data.in_({"adm:ban", "adm:unban", "adm:set_max_t", "adm:set_daily"}))
async def cb_adm_user_prompts(cb: CallbackQuery, state: FSMContext) -> None:
    if not is_admin(cb.from_user.id):
        await cb.answer("🚫 Admin Only!", show_alert=True)
        return
    action = cb.data.split(":")[1]
    mapping = {
        "ban": (BotStates.waiting_ban_id, "🚫 যে ইউজারকে <b>BAN</b> করতে চান তার <b>User ID</b> পাঠান:"),
        "unban": (BotStates.waiting_unban_id, "✅ যে ইউজারকে <b>UNBAN</b> করতে চান তার <b>User ID</b> পাঠান:"),
        "set_max_t": (BotStates.waiting_max_targets, "🎯 প্রতি রিকোয়েস্টে ইউজারের <b>Max Targets</b> সংখ্যা পাঠান (যেমন: <code>50</code>):"),
        "set_daily": (BotStates.waiting_daily_limit, "📅 ইউজারের <b>Daily Limit</b> সংখ্যা পাঠান (যেমন: <code>200</code>):"),
    }
    st, prompt = mapping[action]
    await state.set_state(st)
    await cb.answer()
    await safe_edit(cb, f"{prompt}\n{CREDIT_FOOTER}", kb_cancel("adm:users"))


@router.message(BotStates.waiting_ban_id)
async def msg_adm_ban(message: Message, state: FSMContext) -> None:
    if not is_admin(message.from_user.id):
        return
    raw = (message.text or "").strip()
    if not raw.isdigit():
        await message.answer("❌ সঠিক Numeric User ID দিন!")
        return
    set_user_ban(int(raw), True)
    await state.clear()
    await message.answer(f"🚫 User <code>{raw}</code> banned successfully!\n{CREDIT_FOOTER}", reply_markup=kb_admin_users())


@router.message(BotStates.waiting_unban_id)
async def msg_adm_unban(message: Message, state: FSMContext) -> None:
    if not is_admin(message.from_user.id):
        return
    raw = (message.text or "").strip()
    if not raw.isdigit():
        await message.answer("❌ সঠিক Numeric User ID দিন!")
        return
    set_user_ban(int(raw), False)
    await state.clear()
    await message.answer(f"✅ User <code>{raw}</code> unbanned successfully!\n{CREDIT_FOOTER}", reply_markup=kb_admin_users())


@router.message(BotStates.waiting_max_targets)
async def msg_adm_max_t(message: Message, state: FSMContext) -> None:
    if not is_admin(message.from_user.id):
        return
    raw = (message.text or "").strip()
    if not raw.isdigit() or int(raw) <= 0:
        await message.answer("❌ পজিটিভ সংখ্যা দিন!")
        return
    set_setting("max_targets_user", raw)
    await state.clear()
    await message.answer(f"🎯 User Max Targets updated to <code>{raw}</code>!\n{CREDIT_FOOTER}", reply_markup=kb_admin_users())


@router.message(BotStates.waiting_daily_limit)
async def msg_adm_daily(message: Message, state: FSMContext) -> None:
    if not is_admin(message.from_user.id):
        return
    raw = (message.text or "").strip()
    if not raw.isdigit() or int(raw) <= 0:
        await message.answer("❌ পজিটিভ সংখ্যা দিন!")
        return
    set_setting("daily_limit_user", raw)
    await state.clear()
    await message.answer(f"📅 User Daily Limit updated to <code>{raw}</code>!\n{CREDIT_FOOTER}", reply_markup=kb_admin_users())


# --- Admin Settings ---
@router.callback_query(F.data == "adm:settings")
async def cb_adm_settings(cb: CallbackQuery) -> None:
    if not is_admin(cb.from_user.id):
        await cb.answer("🚫 Admin Only!", show_alert=True)
        return
    await cb.answer()
    await safe_edit(
        cb,
        f"⚙️ <b>{BRAND_NAME} ENGINE & BOT SETTINGS</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"বাটনে ক্লিক করে যেকোনো সেটিংস ইনস্ট্যান্ট পরিবর্তন করুন:\n"
        f"{CREDIT_FOOTER}",
        kb_admin_settings(),
    )


@router.callback_query(F.data.startswith("adm:tog:"))
async def cb_adm_toggle(cb: CallbackQuery) -> None:
    if not is_admin(cb.from_user.id):
        await cb.answer("🚫 Admin Only!", show_alert=True)
        return
    key = cb.data.split(":")[2]
    new_val = "0" if get_setting(key) == "1" else "1"
    set_setting(key, new_val)
    await cb.answer(f"✅ Updated {key} -> {'ON' if new_val == '1' else 'OFF'}")
    await safe_edit(
        cb,
        f"⚙️ <b>{BRAND_NAME} ENGINE & BOT SETTINGS</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"বাটনে ক্লিক করে যেকোনো সেটিংস ইনস্ট্যান্ট পরিবর্তন করুন:\n"
        f"{CREDIT_FOOTER}",
        kb_admin_settings(),
    )


CYCLE_OPTIONS = {
    "max_concurrent_logins": ["5", "10", "15", "25", "40"],
    "login_stagger_sec": ["0.5", "1.0", "2.0", "3.0"],
    "max_retries": ["2", "3", "4", "6"],
    "default_threads": ["10", "20", "30", "50"],
}


@router.callback_query(F.data.startswith("adm:cyc:"))
async def cb_adm_cycle(cb: CallbackQuery) -> None:
    if not is_admin(cb.from_user.id):
        await cb.answer("🚫 Admin Only!", show_alert=True)
        return
    key = cb.data.split(":")[2]
    opts = CYCLE_OPTIONS.get(key, [])
    if not opts:
        await cb.answer()
        return
    cur = get_setting(key)
    nxt = opts[(opts.index(cur) + 1) % len(opts)] if cur in opts else opts[0]
    set_setting(key, nxt)
    await cb.answer(f"⚡ {key} -> {nxt}")
    await safe_edit(
        cb,
        f"⚙️ <b>{BRAND_NAME} ENGINE & BOT SETTINGS</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"বাটনে ক্লিক করে যেকোনো সেটিংস ইনস্ট্যান্ট পরিবর্তন করুন:\n"
        f"{CREDIT_FOOTER}",
        kb_admin_settings(),
    )


# --- Admin Stats & Backup ---
@router.callback_query(F.data == "adm:stats")
async def cb_adm_stats(cb: CallbackQuery) -> None:
    if not is_admin(cb.from_user.id):
        await cb.answer("🚫 Admin Only!", show_alert=True)
        return
    st = get_system_stats()
    lines = [
        f"📈 <b>{BRAND_NAME} LIVE ANALYTICS</b>",
        "━━━━━━━━━━━━━━━━━━━━━━",
        f"👥 <b>Users:</b> <code>{st['total_users']}</code> | 🚫 <b>Banned:</b> <code>{st['banned_users']}</code>",
        f"📦 <b>Accounts:</b> <code>{len(load_accounts())}</code> | ⚡ <b>Active Jobs:</b> <code>{ACTIVE_JOBS}</code>",
        f"🟢 <b>Follows:</b> <code>{st['total_follows']}</code> | 🔴 <b>Unfollows:</b> <code>{st['total_unfollows']}</code>",
        f"📊 <b>Total Jobs:</b> <code>{st['total_jobs']}</code> | ⏱️ <b>Uptime:</b> <code>{format_uptime()}</code>",
        "\n🧾 <b>Recent Jobs:</b>",
    ]
    if not st["recent_jobs"]:
        lines.append("<i>No jobs yet.</i>")
    else:
        for uid, act, t_uid, reg, ok, fl, dt in st["recent_jobs"]:
            ic = "🟢" if act == "follow" else "🔴"
            lines.append(f"{ic} U:<code>{uid}</code> -> <code>{t_uid}</code> [{reg.upper()}] ✅{ok} ❌{fl}")
    lines.append(CREDIT_FOOTER)
    await cb.answer()
    await safe_edit(cb, "\n".join(lines), kb_admin_home())


@router.callback_query(F.data == "adm:backup")
async def cb_adm_backup(cb: CallbackQuery) -> None:
    if not is_admin(cb.from_user.id):
        await cb.answer("🚫 Admin Only!", show_alert=True)
        return
    ensure_accounts_file()
    await cb.answer("💾 Sending full backup...")
    if os.path.exists(ACCOUNTS_FILE):
        await cb.message.answer_document(
            FSInputFile(ACCOUNTS_FILE),
            caption=f"📦 <b>{BRAND_NAME} accounts.json Backup</b>",
        )
    if os.path.exists(DB_FILE):
        await cb.message.answer_document(
            FSInputFile(DB_FILE),
            caption=f"🗄️ <b>{BRAND_NAME} SQLite DB Backup</b>\n{CREDIT_FOOTER}",
        )


# ==============================================================================
#  🚀 MAIN ENTRY POINT
# ==============================================================================
async def main() -> None:
    _verify_xenon_integrity()

    if not BOT_TOKEN or BOT_TOKEN == "9157271549:AAGUqijBtxfbL4KaRAW1eQaVxyBbpnYAJxA":
        raise SystemExit(
            "❌ ERROR: bot.py ফাইলের উপরে BOT_TOKEN এবং ADMIN_ID বসান, তারপর রান করুন!"
        )

    init_db()
    ensure_accounts_file()

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)

    print("╔══════════════════════════════════════════════════════╗")
    print(f"║   🔥 {BRAND_NAME} CRAFT FOLLOW TELEGRAM BOT STARTED 🔥     ║")
    print(f"║   📢 CHANNEL : {MAIN_CHANNEL:<37} ║")
    print(f"║   👑 MAKER   : {MAKER_NAME:<37} ║")
    print("╚══════════════════════════════════════════════════════╝")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
