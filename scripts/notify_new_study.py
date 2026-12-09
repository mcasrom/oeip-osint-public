#!/usr/bin/env python3
"""Aviso de nuevos estudios de OEIP a la lista confirmada.

Lee el índice público (estudios.json), compara con el estado local y envía un
correo a las personas confirmadas con source=oeip. La primera ejecución siembra
el estado y no envía nada.

Uso:
  python3 notify_new_study.py --dry
  python3 notify_new_study.py --seed
  python3 notify_new_study.py            # envía si hay estudios nuevos
"""
from __future__ import annotations

import json
import os
import sqlite3
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from html import escape
from pathlib import Path

INDEX = Path(os.environ.get("OEIP_ESTUDIOS_JSON", "/var/www/oeip-public/data/v1/estudios.json"))
DB = Path(os.environ.get("OEIP_SUBS_DB", "/home/deploy/suscripciones/data/subs.db"))
ENV = Path(os.environ.get("OEIP_RESEND_ENV", "/home/deploy/newsletter/.env"))
STATE = Path(os.environ.get("OEIP_NOTIFY_STATE", "/home/deploy/scripts/state/oeip_notify.json"))
BASE = "https://oeip.pruebapublica.com"
DRY = "--dry" in sys.argv
SEED = "--seed" in sys.argv


def load_env() -> dict[str, str]:
    out: dict[str, str] = {}
    try:
        for line in ENV.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                out[key.strip()] = value.strip().strip('"').strip("'")
    except OSError as exc:
        print(f"oeip-aviso: no se pudo leer {ENV}: {exc}", file=sys.stderr)
    return out


def load_state() -> set[str]:
    try:
        data = json.loads(STATE.read_text(encoding="utf-8"))
        return {str(x) for x in data.get("seen", [])}
    except (OSError, ValueError):
        return set()


def save_state(seen: set[str]) -> None:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps({"seen": sorted(seen), "updated": datetime.now(timezone.utc).isoformat(timespec="seconds")}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, STATE)


def studies() -> list[dict]:
    data = json.loads(INDEX.read_text(encoding="utf-8"))
    return [s for s in data.get("studies", []) if s.get("id") and s.get("page")]


def confirmed() -> list[dict]:
    if not DB.exists():
        return []
    with sqlite3.connect(DB) as conn:
        conn.row_factory = sqlite3.Row
        return list(conn.execute(
            "SELECT id,email FROM subscribers WHERE status='confirmed' AND (source='oeip' OR tags LIKE '%oeip%') ORDER BY created_at"
        ))


def email_html(item: dict, token: str) -> str:
    title = escape(item.get("title", "Nuevo estudio OEIP"))
    desc = escape(item.get("source", "OEIP"))
    url = BASE + item["page"]
    unsub = f"{BASE}/api/unsubscribe?id={token}"
    return f'''<!doctype html><html lang="es"><body style="margin:0;background:#f7f2e8;color:#1e292d;font-family:Georgia,serif">
<div style="max-width:620px;margin:0 auto;padding:32px 22px">
<p style="font-family:Lato,Arial,sans-serif;font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:#b4532a">OEIP</p>
<h1 style="font-size:28px;line-height:1.2;margin:10px 0 14px">{title}</h1>
<p style="font-size:16px;line-height:1.65">Hay un análisis nuevo en el Observatorio de Encuestas e Indicadores Públicos.</p>
<p style="font-size:13px;line-height:1.6;color:#59636e">{desc}</p>
<p style="margin:26px 0"><a href="{escape(url)}" style="display:inline-block;background:#123c46;color:#fff;text-decoration:none;padding:12px 18px">Leer el estudio</a></p>
<p style="font-size:12px;line-height:1.6;color:#69777a">Recibes este aviso porque confirmaste la suscripción en OEIP. No hay envíos diarios ni publicidad.</p>
<p style="font-size:12px"><a href="{escape(unsub)}" style="color:#69777a">Darse de baja</a></p>
</div></body></html>'''


def send(email: str, item: dict, env: dict[str, str]) -> bool:
    key = env.get("RESEND_API_KEY", "")
    if not key:
        print("oeip-aviso: RESEND_API_KEY no configurada", file=sys.stderr)
        return False
    sender = env.get("RESEND_FROM", "newsletter@viajeinteligencia.com")
    if "<" not in sender:
        sender = f"OEIP <{sender}>"
    url = BASE + item["page"]
    subject = f"Nuevo estudio en OEIP: {item.get('title', 'análisis')}"
    payload = json.dumps({
        "from": sender,
        "to": [email],
        "reply_to": "info@pruebapublica.com",
        "subject": subject,
        "text": f"Hay un análisis nuevo en OEIP: {item.get('title', '')}\n\n{url}\n\nBaja: {BASE}/api/unsubscribe?id={token_for(email)}\n",
        "html": email_html(item, token_for(email)),
    }).encode()
    req = urllib.request.Request(
        "https://api.resend.com/emails", data=payload, method="POST",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                 "User-Agent": "Mozilla/5.0 (compatible; OEIP/1.0)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return 200 <= resp.status < 300
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as exc:
        print(f"oeip-aviso: fallo al enviar a {email}: {exc}", file=sys.stderr)
        return False


def token_for(email: str) -> str:
    with sqlite3.connect(DB) as conn:
        row = conn.execute("SELECT id FROM subscribers WHERE email=? AND status='confirmed'", (email,)).fetchone()
    return row[0] if row else ""


def main() -> int:
    items = studies()
    current = {s["id"]: s for s in items}
    seen = load_state()
    new = [s for s in items if s["id"] not in seen]
    if not seen or SEED:
        if DRY:
            print(f"[dry] seed: {len(current)} estudios, sin envío")
        else:
            save_state(set(current))
            print(f"seed: {len(current)} estudios marcados, sin envío")
        return 0
    if not new:
        print("sin estudios nuevos")
        return 0
    print(f"nuevos: {', '.join(s['id'] for s in new)}")
    if DRY:
        print(f"[dry] se enviarían {len(new)} avisos a {len(confirmed())} suscriptores")
        return 0
    env = load_env()
    recipients = confirmed()
    if not recipients:
        save_state(seen | set(current))
        print("sin suscriptores OEIP confirmados; estudios marcados")
        return 0
    ok = True
    for person in recipients:
        for study in new:
            if not send(person["email"], study, env):
                ok = False
    if ok:
        save_state(seen | set(current))
        print(f"enviados {len(new)} avisos a {len(recipients)} suscriptores")
        return 0
    print("envío incompleto; se reintentará en la próxima ejecución", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
