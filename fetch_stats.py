"""
يقرأ الصفقات المغلقة من MT5 ويكتب stats.json بهالشكل:
{"wins": 75, "losses": 45, "today": 2, "winrate": 63, "streak": 3, "streak_type": "win",
 "today_pct": 1.25, "at": "2026-12-21T09:50:00Z"}

ما بيكتب رقم الحساب ولا الرصيد ولا أي كلمة سر.

المتغيرات (Environment):
  MT5_LOGIN, MT5_PASSWORD, MT5_SERVER  -> إذا فاضيين، بيستعمل الحساب المفتوح حالياً بالـ MT5 (للتجربة المحلية)
  MT5_PATH          مسار terminal64.exe (اختياري)
  MT5_PORTABLE      "1" لتشغيل MT5 بوضع portable (بالـ GitHub Actions)
  SERVER_TZ_OFFSET  فرق توقيت سيرفر البروكر عن UTC بالساعات (افتراضي 2) لحساب "اليوم"
  OUT_FILE          مسار ملف النتيجة (افتراضي stats.json)
"""
import json
import os
import sys
import time
from collections import defaultdict
from datetime import datetime, timedelta, timezone

import MetaTrader5 as mt5


def env(name, default=""):
    v = os.environ.get(name, "").strip()
    return v if v else default


def connect():
    kwargs = {"timeout": 120_000}
    path = env("MT5_PATH")
    if env("MT5_PORTABLE") == "1":
        kwargs["portable"] = True
    login = env("MT5_LOGIN")
    if login:
        kwargs.update(login=int(login), password=env("MT5_PASSWORD"), server=env("MT5_SERVER"))

    for attempt in range(1, 4):
        ok = mt5.initialize(path, **kwargs) if path else mt5.initialize(**kwargs)
        if ok and mt5.account_info() is not None:
            return
        print(f"connect attempt {attempt} failed: {mt5.last_error()}", file=sys.stderr)
        mt5.shutdown()
        time.sleep(10)
    sys.exit("Could not log in to MT5")


def closed_positions():
    """يرجّع صافي ربح كل صفقة مسكّرة + وقت إغلاقها (بتوقيت السيرفر)."""
    deals = None
    # بعد تسجيل الدخول ممكن السجل ياخد ثواني ليتحمّل
    for _ in range(6):
        deals = mt5.history_deals_get(datetime(2000, 1, 1), datetime.now() + timedelta(days=2))
        if deals:
            break
        time.sleep(5)
    if deals is None:
        sys.exit(f"history_deals_get failed: {mt5.last_error()}")

    trade_types = {mt5.DEAL_TYPE_BUY, mt5.DEAL_TYPE_SELL}
    exits = {mt5.DEAL_ENTRY_OUT, mt5.DEAL_ENTRY_OUT_BY, mt5.DEAL_ENTRY_INOUT}

    net = defaultdict(float)
    closed_at = {}
    for d in deals:
        if d.type not in trade_types:
            continue  # إيداع، سحب، بونص... مش صفقات
        pid = d.position_id
        # العمولة على صفقة الفتح كمان بتنحسب على نفس المركز
        net[pid] += d.commission + getattr(d, "fee", 0.0)
        if d.entry in exits:
            net[pid] += d.profit + d.swap
            closed_at[pid] = max(closed_at.get(pid, 0), d.time)

    # بس المراكز اللي إلها إغلاق (حتى لو مسكّرة جزئياً، منعدّها مرة وحدة)
    return [(net[pid], closed_at[pid]) for pid in closed_at]


def main():
    connect()
    try:
        positions = closed_positions()
        info = mt5.account_info()
        balance = info.balance if info else 0.0  # بس للحساب، ما بينكتب بالملف
    finally:
        mt5.shutdown()

    offset = float(env("SERVER_TZ_OFFSET", "2"))
    server_today = (datetime.now(timezone.utc) + timedelta(hours=offset)).date()

    wins = sum(1 for p, _ in positions if p > 0)
    losses = sum(1 for p, _ in positions if p < 0)
    # d.time هو وقت السيرفر مكتوب كأنه UTC
    todays = [
        p for p, t in positions
        if datetime.fromtimestamp(t, timezone.utc).date() == server_today
    ]

    # نسبة الربح من الصفقات الرابحة والخاسرة (بدون التعادل)
    decided = wins + losses
    winrate = round(wins * 100 / decided) if decided else 0

    # السلسلة الحالية: كم ربح أو خسارة ورا بعض من آخر صفقة
    streak, streak_type = 0, ""
    for p, _ in sorted(positions, key=lambda x: x[1], reverse=True):
        if p == 0:
            continue
        kind = "win" if p > 0 else "loss"
        if not streak_type:
            streak_type = kind
        if kind != streak_type:
            break
        streak += 1

    # ربح اليوم كنسبة من الرصيد ببداية اليوم (الرصيد نفسه ما بينكتب)
    today_net = sum(todays)
    start_balance = balance - today_net
    today_pct = round(today_net * 100 / start_balance, 2) if start_balance > 0 else 0.0

    stats = {
        "wins": wins,
        "losses": losses,
        "today": len(todays),
        "winrate": winrate,
        "streak": streak,
        "streak_type": streak_type,
        "today_pct": today_pct,
        "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    out = env("OUT_FILE", "stats.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(stats, f)
    print(json.dumps(stats))


if __name__ == "__main__":
    main()
