"""Salva e carrega o estado do painel.

Com SUPABASE_URL e SUPABASE_KEY (em .streamlit/secrets.toml ou no ambiente), o estado fica
numa linha da tabela `app_state` do Supabase. Sem eles, fica em dados/estado.json.
"""
import json
import os
from pathlib import Path

import requests

PATH = Path(os.environ.get("RUMO_DADOS") or Path(__file__).parent / "dados" / "estado.json")
TABLE = "app_state"
ROW_ID = "principal"
TIMEOUT = 15

DEFAULT = {
    "progress": {},   # item_id -> {"done": bool, "at": "AAAA-MM-DD"}
    "studies": [],    # {"id", "date", "hours", "topic"}
    "opps": [],       # {"id", "company", "kind", "cur", "value", "link", "notes", "status", "date"}
    "income": [],     # {"id", "month", "src", "amount", "cur"}
    "radar": {},      # id da vaga do radar -> "added" | "discarded"
    "trailhead": {},  # {"slug", "last", "checked", "hist": {data: números}, "auto": [itens já marcados]}
    "settings": {"usd": 5.5, "eur": 6.0, "goal": 11.0, "dark": True},
}


class StorageError(RuntimeError):
    pass


def secret(name):
    """Lê um segredo do Streamlit ou, na falta dele, do ambiente."""
    try:
        import streamlit as st
        value = st.secrets.get(name)
    except Exception:  # sem secrets.toml
        value = None
    return value or os.environ.get(name)


def _supabase():
    if os.environ.get("RUMO_DADOS"):  # caminho local forçado (testes)
        return None
    url, key = secret("SUPABASE_URL"), secret("SUPABASE_KEY")
    if not (url and key):
        return None
    headers = {"apikey": key, "Content-Type": "application/json"}
    if key.startswith("eyJ"):  # chave antiga em formato JWT (service_role)
        headers["Authorization"] = f"Bearer {key}"
    return f"{url.rstrip('/')}/rest/v1/{TABLE}", headers


def backend() -> str:
    return "supabase" if _supabase() else "local"


def _merge(data: dict) -> dict:
    out = {k: (v.copy() if isinstance(v, (dict, list)) else v) for k, v in DEFAULT.items()}
    for k in out:
        if k in data:
            out[k] = data[k]
    out["settings"] = {**DEFAULT["settings"], **data.get("settings", {})}
    return out


def _load_file() -> dict:
    if PATH.exists():
        try:
            return json.loads(PATH.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            # Mantém uma cópia do arquivo ilegível em vez de sobrescrevê-lo.
            PATH.replace(PATH.with_suffix(".corrompido.json"))
    return {}


def load() -> dict:
    sb = _supabase()
    if not sb:
        return _merge(_load_file())
    endpoint, headers = sb
    try:
        r = requests.get(endpoint, headers=headers, params={"id": f"eq.{ROW_ID}", "select": "data"}, timeout=TIMEOUT)
    except requests.RequestException as e:
        raise StorageError(f"Sem conexão com o Supabase: {e}") from e
    if r.status_code != 200:
        raise StorageError(f"Supabase respondeu {r.status_code}: {r.text[:300]}")
    rows = r.json()
    if rows:
        return _merge(rows[0]["data"])
    # Primeira vez na nuvem: leva junto o que já existir no arquivo local.
    state = _merge(_load_file())
    save(state)
    return state


def save(state: dict) -> None:
    sb = _supabase()
    if not sb:
        PATH.parent.mkdir(parents=True, exist_ok=True)
        tmp = PATH.with_suffix(".tmp")
        tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, PATH)
        return
    endpoint, headers = sb
    try:
        r = requests.post(endpoint, headers={**headers, "Prefer": "resolution=merge-duplicates,return=minimal"},
                          params={"on_conflict": "id"}, json={"id": ROW_ID, "data": state}, timeout=TIMEOUT)
    except requests.RequestException as e:
        raise StorageError(f"Sem conexão com o Supabase: {e}") from e
    if r.status_code not in (200, 201, 204):
        raise StorageError(f"Supabase respondeu {r.status_code}: {r.text[:300]}")


RADAR_PATH = Path(__file__).parent / "dados" / "radar.json"


def load_radar() -> dict:
    """Vagas encontradas nas buscas (arquivo gerado fora do app)."""
    try:
        return json.loads(RADAR_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"atualizado": "", "perfil": {"resumo": "", "tags": []}, "itens": [], "buscas": []}
