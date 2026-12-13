from datetime import datetime, timedelta, timezone

TAIPEI_TZ = timezone(timedelta(hours=8))


def tw_now() -> datetime:
    """回傳台北時間 (UTC+8) 的 naive datetime，與前端 datetime-local 及資料庫保持一致。"""
    return datetime.now(TAIPEI_TZ).replace(tzinfo=None)
