"""Lê o perfil público do Trailhead.

Usa o mesmo serviço GraphQL que a página pública do perfil usa. Ele não é documentado pela
Salesforce: se mudar, fetch() levanta TrailheadError e o painel mostra o último valor salvo.
"""
import re

import requests

ENDPOINT = "https://profile.api.trailhead.com/graphql"
TIMEOUT = 20
PAGE = 50
MAX_PAGES = 40

Q_STATS = """
query Stats($slug: String, $hasSlug: Boolean!) {
  profile(slug: $slug) @include(if: $hasSlug) {
    ... on PublicProfile {
      trailheadStats {
        earnedPointsSum earnedBadgesCount completedTrailCount superbadgeCount
        rank { title } nextRank { title requiredPointsSum requiredBadgesCount }
      }
      credential { certifications { title dateCompleted status { title expired } } }
    }
  }
}"""

Q_AWARDS = """
query Awards($slug: String, $hasSlug: Boolean!, $count: Int, $after: String) {
  profile(slug: $slug) @include(if: $hasSlug) {
    ... on PublicProfile {
      earnedAwards(first: $count, after: $after) {
        edges { node {
          ... on EarnedAwardBase { award { title type content { webUrl } } }
          ... on EarnedAwardSelf { earnedAt earnedPointsSum }
        } }
        pageInfo { endCursor hasNextPage }
      }
    }
  }
}"""

# item do plano -> como reconhecer no Trailhead
#   ("badge", [palavras]) : algum badge cujo título contém uma das palavras
#   ("cert", regex)       : alguma certificação ativa cujo título casa com a regex
#   ("superbadges", n)    : pelo menos n superbadges
RULES = {
    "f1-3": ("badge", ["data modeling"]),
    "f1-4": ("badge", ["data security"]),
    "f1-5": ("badge", ["flow builder", "record-triggered flow", "screen flow"]),
    "f1-6": ("badge", ["reports & dashboards", "reports and dashboards"]),
    "f1-11": ("cert", r"^(salesforce )?(certified )?(platform )?administrator$"),
    "f2-1": ("badge", ["apex basics"]),
    "f2-2": ("badge", ["apex triggers"]),
    "f2-3": ("badge", ["apex testing"]),
    "f2-4": ("badge", ["asynchronous apex"]),
    "f2-5": ("badge", ["apex integration services"]),
    "f2-7": ("badge", ["lightning web components basics"]),
    "f2-8": ("superbadges", 2),
    "f2-11": ("cert", r"platform developer( i| 1)?$"),
    "f4-2": ("cert", r"platform developer (ii|2)$|javascript developer"),
}


class TrailheadError(RuntimeError):
    pass


def slug_from(text):
    """Aceita o link do perfil ou só o usuário e devolve o usuário."""
    text = (text or "").strip().rstrip("/")
    if not text:
        return ""
    m = re.search(r"(?:trailblazer/|/id/)([^/?#]+)", text)
    return m.group(1) if m else text.split("?")[0].split("/")[-1]


def _post(query, variables):
    try:
        r = requests.post(ENDPOINT, json={"query": query, "variables": variables}, timeout=TIMEOUT)
    except requests.RequestException as e:
        raise TrailheadError(f"sem conexão com o Trailhead ({type(e).__name__})") from e
    if r.status_code != 200:
        raise TrailheadError(f"Trailhead respondeu {r.status_code}")
    body = r.json()
    if body.get("errors"):
        msg = body["errors"][0].get("message", "erro")
        raise TrailheadError("perfil não encontrado ou privado" if "not be found" in msg else f"Trailhead: {msg}")
    prof = (body.get("data") or {}).get("profile")
    if prof is None:
        raise TrailheadError("perfil não encontrado ou privado")
    return prof


def _iso(text):
    """'2018-4-5' -> '2018-04-05'."""
    m = re.match(r"(\d{4})-(\d{1,2})-(\d{1,2})", text or "")
    return f"{m[1]}-{int(m[2]):02d}-{int(m[3]):02d}" if m else ""


def fetch(slug):
    """Devolve um resumo do perfil: números, certificações e badges."""
    if not slug:
        raise TrailheadError("perfil não informado")
    v = {"slug": slug, "hasSlug": True}
    p = _post(Q_STATS, v)
    st = p.get("trailheadStats") or {}
    nxt = st.get("nextRank") or {}
    certs = [{"title": c.get("title", ""), "date": _iso(c.get("dateCompleted")),
              "status": (c.get("status") or {}).get("title", ""),
              "expired": bool((c.get("status") or {}).get("expired"))
              or (c.get("status") or {}).get("title", "").lower() in ("retired", "expired", "inactive")}
             for c in ((p.get("credential") or {}).get("certifications") or [])]

    awards, after = [], None
    for _ in range(MAX_PAGES):
        a = _post(Q_AWARDS, {**v, "count": PAGE, "after": after}).get("earnedAwards") or {}
        for e in a.get("edges") or []:
            n = e.get("node") or {}
            aw = n.get("award") or {}
            awards.append({"title": aw.get("title", ""), "type": aw.get("type", ""),
                           "url": (aw.get("content") or {}).get("webUrl") or "",
                           "at": _iso(n.get("earnedAt")), "points": n.get("earnedPointsSum") or 0})
        info = a.get("pageInfo") or {}
        if not info.get("hasNextPage"):
            break
        after = info.get("endCursor")

    supers = st.get("superbadgeCount")
    if supers is None:
        supers = sum(a["type"] == "SUPERBADGE" for a in awards)
    return {
        "points": int(st.get("earnedPointsSum") or 0),
        "badges": int(st.get("earnedBadgesCount") or 0),
        "trails": int(st.get("completedTrailCount") or 0),
        "superbadges": int(supers or 0),
        "rank": (st.get("rank") or {}).get("title", ""),
        "next_rank": nxt.get("title", ""),
        "next_points": nxt.get("requiredPointsSum"),
        "next_badges": nxt.get("requiredBadgesCount"),
        "certs": certs,
        "awards": sorted(awards, key=lambda a: a["at"], reverse=True),
    }


def matches(data):
    """item do plano -> data em que foi cumprido segundo o Trailhead (AAAA-MM-DD ou "")."""
    out = {}
    for item, (kind, arg) in RULES.items():
        if kind == "badge":
            hits = [a["at"] for a in data["awards"] if any(w in a["title"].lower() for w in arg)]
            if hits:
                out[item] = min(hits) if all(hits) else ""
        elif kind == "cert":
            hits = [c["date"] for c in data["certs"]
                    if not c["expired"] and re.search(arg, c["title"].strip().lower())]
            if hits:
                out[item] = min(hits) if all(hits) else ""
        elif kind == "superbadges":
            sb = sorted(a["at"] for a in data["awards"] if a["type"] == "SUPERBADGE")
            if data["superbadges"] >= arg:
                out[item] = sb[arg - 1] if len(sb) >= arg else ""
    return out
