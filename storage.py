"""Salva e carrega o estado do painel num arquivo JSON local."""
import json
import os
from pathlib import Path

PATH = Path(os.environ.get("RUMO_DADOS") or Path(__file__).parent / "dados" / "estado.json")

DEFAULT = {
    "progress": {},   # item_id -> {"done": bool, "at": "AAAA-MM-DD"}
    "studies": [],    # {"id", "date", "hours", "topic"}
    "opps": [],       # {"id", "company", "kind", "cur", "value", "link", "notes", "status", "date"}
    "income": [],     # {"id", "month", "src", "amount", "cur"}
    "radar": {},      # id da vaga do radar -> "added" | "discarded"
    "settings": {"usd": 5.5, "eur": 6.0, "goal": 11.0, "dark": True},
}


def load() -> dict:
    data = {}
    if PATH.exists():
        try:
            data = json.loads(PATH.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            # Mantém uma cópia do arquivo ilegível em vez de sobrescrevê-lo.
            PATH.replace(PATH.with_suffix(".corrompido.json"))
    out = {k: (v.copy() if isinstance(v, (dict, list)) else v) for k, v in DEFAULT.items()}
    for k in out:
        if k in data:
            out[k] = data[k]
    out["settings"] = {**DEFAULT["settings"], **data.get("settings", {})}
    return out


def save(state: dict) -> None:
    PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, PATH)


RADAR_PATH = Path(__file__).parent / "dados" / "radar.json"


def load_radar() -> dict:
    """Vagas encontradas nas buscas (arquivo gerado fora do app)."""
    try:
        return json.loads(RADAR_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"atualizado": "", "perfil": {"resumo": "", "tags": []}, "itens": [], "buscas": []}
