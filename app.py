"""Rumo Salesforce: painel de transição de carreira (Química → Salesforce Dev).

Rodar:  streamlit run app.py
"""
import datetime as dt
import hmac
import uuid
from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import storage
import trailhead
from plano import (ALL_ITEMS, DEADLINE, INICIO, META_EXTERIOR, META_EXTRA, MOEDAS,
                   PHASES, SALARIO_ATUAL, STATUS, TIPOS)

st.set_page_config(page_title="Rumo Salesforce", page_icon=":material/signpost:",
                   layout="wide", initial_sidebar_state="collapsed")

# ───────────────────────── senha (opcional) ─────────────────────────
APP_PASSWORD = storage.secret("APP_PASSWORD")
if APP_PASSWORD and not st.session_state.get("auth"):
    _, mid, _ = st.columns([1, 1.2, 1])
    with mid, st.form("login"):
        st.markdown("#### Rumo Salesforce")
        pw = st.text_input("Senha", type="password")
        if st.form_submit_button("Entrar", width="stretch"):
            if hmac.compare_digest(pw.encode(), str(APP_PASSWORD).encode()):
                st.session_state.auth = True
                st.rerun()
            st.error("Senha incorreta.")
    st.stop()

# ───────────────────────── estado ─────────────────────────
BACKEND = storage.backend()
if "db" not in st.session_state:
    try:
        st.session_state.db = storage.load()
    except storage.StorageError as e:
        st.error(f"Não consegui carregar seus dados. Nada foi alterado. Detalhe: {e}")
        st.button("Tentar de novo")
        st.stop()
db = st.session_state.db
S = db["settings"]


def persist():
    try:
        storage.save(db)
    except storage.StorageError as e:
        st.toast(f"Não salvou: {e}", icon=":material/error:")


if "dark" not in st.session_state:
    st.session_state.dark = bool(S.get("dark", True))
DARK = st.session_state.dark

# ───────────────────────── tema ─────────────────────────
THEMES = {
    "dark": dict(
        bg="#050b1a", bgimg="radial-gradient(1200px 600px at 15% -10%, #0c2346 0%, transparent 60%), radial-gradient(900px 500px at 100% 0%, #1a1240 0%, transparent 55%), #050b1a",
        card="rgba(11,22,44,.82)", solid="#0b162c", line="rgba(56,189,248,.16)", glow="0 0 0 1px rgba(56,189,248,.05), 0 10px 30px rgba(0,0,0,.35)",
        ink="#e8eef8", mu="#8b9dbb", field="#0a1428", grid="rgba(148,163,184,.10)", track="rgba(148,163,184,.14)",
        cyan="#22d3ee", lime="#a3e635", pink="#f472b6", purple="#8b5cf6", orange="#fbbf24", blue="#3b82f6",
        heat0="#0f1d3a", btn="#12244a", btnink="#e8eef8", chip="rgba(34,211,238,.14)"),
    "light": dict(
        bg="#eef3fb", bgimg="radial-gradient(1200px 600px at 15% -10%, #dcebff 0%, transparent 60%), radial-gradient(900px 500px at 100% 0%, #ece6ff 0%, transparent 55%), #eef3fb",
        card="rgba(255,255,255,.92)", solid="#ffffff", line="#dbe4f1", glow="0 1px 2px rgba(15,23,42,.05), 0 8px 24px rgba(15,23,42,.06)",
        ink="#0b1630", mu="#5a6a86", field="#ffffff", grid="rgba(15,23,42,.08)", track="rgba(15,23,42,.08)",
        cyan="#0891b2", lime="#65a30d", pink="#db2777", purple="#7c3aed", orange="#d97706", blue="#2563eb",
        heat0="#e8eef8", btn="#ffffff", btnink="#0b1630", chip="rgba(8,145,178,.10)"),
}
C = THEMES["dark" if DARK else "light"]

CSS_VARS = ":root{" + "".join(f"--{k}:{v};" for k, v in C.items()) + "}"
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
html,body,.stApp,[class*="css"]{font-family:'Plus Jakarta Sans',system-ui,sans-serif}
.stApp{background:var(--bgimg);color:var(--ink)}
header[data-testid="stHeader"]{background:transparent;height:0}
[data-testid="stToolbar"]{right:12px;top:6px}
.block-container{padding:1.1rem 1.6rem 2rem;max-width:1600px}
.stApp p,.stApp li,.stApp label,.stMarkdown,.stApp h1,.stApp h2,.stApp h3{color:var(--ink)}
[data-testid="stWidgetLabel"] p{color:var(--mu)!important;font-size:13px!important}
[data-testid="stVerticalBlock"]{gap:.75rem}
/* cartões */
[class*="st-key-card"]{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px 16px 10px;box-shadow:var(--glow);backdrop-filter:blur(6px)}
[class*="st-key-card"] [data-testid="stVerticalBlock"]{gap:.35rem}
.ct{font-weight:700;font-size:15px;color:var(--ink);line-height:1.2}
.cs{font-size:12px;color:var(--mu);margin-bottom:4px}
/* cabeçalho */
.brand{display:flex;gap:12px;align-items:center}
.logo{width:44px;height:44px;border-radius:12px;display:grid;place-items:center;background:linear-gradient(135deg,var(--cyan),var(--purple));box-shadow:0 0 22px color-mix(in srgb,var(--cyan) 45%,transparent)}
.brand b{display:block;font-size:20px;font-weight:800;color:var(--ink);line-height:1.1}
.brand span{font-size:12.5px;color:var(--mu)}
.meta-top{font-size:12.5px;color:var(--mu);text-align:right;line-height:1.5}
.meta-top b{color:var(--ink)}
/* insights */
.ins{display:flex;gap:12px;align-items:flex-start;font-size:13.5px;color:var(--ink);line-height:1.45;min-height:58px}
.ins i{flex:none;width:34px;height:34px;border-radius:10px;display:grid;place-items:center;font-style:normal;font-weight:800}
.ins b{color:var(--ink)}
/* KPI */
.kh{display:flex;justify-content:space-between;align-items:center;font-size:13px;color:var(--mu);font-weight:600}
.kh .dot{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:7px;vertical-align:1px}
.pill{font-size:11.5px;font-weight:700;padding:2px 8px;border-radius:999px;white-space:nowrap}
.up{color:var(--lime);background:color-mix(in srgb,var(--lime) 16%,transparent)}
.down{color:var(--pink);background:color-mix(in srgb,var(--pink) 16%,transparent)}
.flat{color:var(--mu);background:var(--track)}
.kv{font-size:38px;font-weight:800;line-height:1.05;color:var(--ink);letter-spacing:-.02em;margin-top:2px}
.kv small{font-size:18px;font-weight:600;color:var(--mu);margin-left:3px}
.ks{font-size:12px;color:var(--mu)}
[class*="st-key-card_kpi"]{min-height:158px}
.ring{width:96px;height:96px;border-radius:50%;margin-left:auto;display:grid;place-items:center;filter:drop-shadow(0 0 10px color-mix(in srgb,var(--lime) 45%,transparent))}
.ring::after{content:"";width:74%;height:74%;border-radius:50%;background:var(--solid)}
.tb td.it{max-width:0;width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.big-pct{font-size:52px;font-weight:800;line-height:1;letter-spacing:-.03em;color:var(--lime);text-shadow:0 0 24px color-mix(in srgb,var(--lime) 45%,transparent)}
/* barras neon */
.nb{margin:9px 0 2px}
.nb .r{display:flex;justify-content:space-between;font-size:13px;font-weight:700;color:var(--ink)}
.nb .r span:last-child{color:var(--lime)}
.nb .t{position:relative;height:9px;border-radius:9px;background:var(--track);margin:5px 0 3px}
.nb .t i{position:absolute;left:0;top:0;bottom:0;border-radius:9px;background:linear-gradient(90deg,color-mix(in srgb,var(--lime) 55%,transparent),var(--lime));box-shadow:0 0 12px color-mix(in srgb,var(--lime) 60%,transparent)}
.nb .t s{position:absolute;top:-4px;bottom:-4px;border-left:2px solid var(--ink);opacity:.7}
.nb small{font-size:11.5px;color:var(--mu)}
/* tabelas */
table.tb{width:100%;border-collapse:collapse;font-size:13px}
.tb th{color:var(--mu);font-weight:600;text-align:left;padding:6px 6px;border-bottom:1px solid var(--line);font-size:12px}
.tb td{padding:7px 6px;border-bottom:1px solid var(--line);color:var(--ink);vertical-align:top}
.tb td.n{text-align:right;white-space:nowrap}
.tb .tag{color:var(--mu);font-size:11.5px}
.hl{background:var(--chip);border-radius:6px;padding:1px 6px;font-weight:700}
.warn{color:var(--pink);font-weight:700}
.ok{color:var(--lime);font-weight:700}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 4px}
.chip{font-size:11.5px;font-weight:600;padding:3px 9px;border-radius:999px;border:1px solid var(--line);color:var(--mu);background:var(--field)}
.rh{display:flex;justify-content:space-between;gap:12px;align-items:flex-start}
.score{flex:none;width:52px;height:52px;border-radius:50%;display:grid;place-items:center;position:relative;filter:drop-shadow(0 0 8px color-mix(in srgb,var(--c) 40%,transparent))}
.score::before{content:"";position:absolute;inset:6px;border-radius:50%;background:var(--solid)}
.score b{position:relative;font-size:15px;color:var(--ink)}
.why{font-size:13px;color:var(--mu);line-height:1.5;margin:4px 0 6px}.why b{color:var(--ink)}
.stLinkButton a{background:var(--btn)!important;color:var(--btnink)!important;border:1px solid var(--line)!important;border-radius:10px}
.stButton button[data-testid="stBaseButton-primary"] p{color:#fff!important;font-weight:700}
.stButton button[data-testid="stBaseButton-primary"]{background:linear-gradient(90deg,var(--cyan),var(--blue));color:#fff;border:0}
.stMultiSelect .react-aria-ComboBox>div:first-of-type{background:var(--field)!important;border-color:var(--line)!important}
.stMultiSelect [data-baseweb="tag"]{background:var(--chip)!important}
.stMultiSelect [data-baseweb="tag"] span{color:var(--cyan)!important}
.empty{color:var(--mu);font-size:13px;padding:18px 0;text-align:center}
/* widgets nos dois temas */
[data-baseweb="input"],[data-baseweb="select"]>div,[data-baseweb="textarea"],[data-baseweb="base-input"]{background:var(--field)!important;border-color:var(--line)!important}
.stApp input,.stApp textarea{color:var(--ink)!important;-webkit-text-fill-color:var(--ink)!important;background:transparent!important}
[data-baseweb="select"] *{color:var(--ink)}
[data-baseweb="popover"] ul,[data-baseweb="popover"] [role="listbox"]{background:var(--solid)!important}
[data-baseweb="popover"] li{color:var(--ink)!important}
.stButton button,.stFormSubmitButton button,.stDownloadButton button{background:var(--btn);color:var(--btnink);border:1px solid var(--line);border-radius:10px;font-weight:600}
.stFormSubmitButton button{background:linear-gradient(90deg,var(--cyan),var(--blue));color:#fff;border:0}
[data-testid="stForm"]{border:1px solid var(--line);border-radius:14px;background:var(--card)}
[data-testid="stExpander"] details{background:var(--card);border:1px solid var(--line);border-radius:14px}
[data-testid="stExpander"] summary p{font-weight:700}
.stTabs [data-baseweb="tab-list"]{gap:6px;border-bottom:1px solid var(--line)}
.stTabs [data-baseweb="tab"] p{color:var(--mu);font-weight:600}
.stTabs [aria-selected="true"] p{color:var(--ink)}
.stTabs [data-baseweb="tab-highlight"]{background:var(--cyan)}
[data-testid="stCheckbox"] label p{color:var(--ink)!important;font-size:14px!important}
[data-testid="stCaptionContainer"]{color:var(--mu)}
[data-testid="stButtonGroup"] button{background:var(--field)!important;color:var(--mu)!important;border-color:var(--line)!important}
[data-testid="stButtonGroup"] button p{color:inherit!important}
[data-testid="stButtonGroup"] button[aria-checked="true"]{background:var(--chip)!important;color:var(--cyan)!important;border-color:var(--cyan)!important}
[data-testid="stExpander"] summary{background:var(--card)!important;color:var(--ink)!important}
[data-testid="stExpander"] summary:hover p{color:var(--cyan)!important}
label:has(input[role="switch"])>div:first-of-type{background:var(--track)!important}
label:has(input[role="switch"]:checked)>div:first-of-type{background:var(--cyan)!important}
.stTabs button:not([role="tab"]):not([data-testid^="stBaseButton"]){background:transparent!important;color:var(--mu)!important}
button[kind^="segmented_control"],[data-testid^="stBaseButton-segmented"]{background:var(--field);color:var(--mu);border-color:var(--line)}
[data-testid="stBaseButton-segmented_controlActive"]{background:var(--chip)!important;color:var(--cyan)!important;border-color:var(--cyan)!important}
"""
st.markdown(f"<style>{CSS_VARS}{CSS}</style>", unsafe_allow_html=True)

# ───────────────────────── utilitários ─────────────────────────
TODAY = dt.date.today()
DIAS = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def brl(v):
    return "R$ " + f"{v:,.0f}".replace(",", ".")


def num(v, d=0):
    return f"{v:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def mlabel(key):  # "2027-03" -> "mar/27"
    y, m = key.split("-")
    return f"{MESES[int(m) - 1]}/{y[2:]}"


def week_start(d):
    return d - dt.timedelta(days=d.weekday())


def to_brl(v, cur):
    return float(v or 0) * {"USD": float(S["usd"]), "EUR": float(S["eur"])}.get(cur, 1.0)


def done(item_id):
    return bool(db["progress"].get(item_id, {}).get("done"))


def phase_pct(p):
    return 100 * sum(done(k[0]) for k in p["itens"]) / len(p["itens"])


def time_pct(p):
    tot = (p["fim"] - p["inicio"]).days or 1
    return max(0.0, min(100.0, 100 * (TODAY - p["inicio"]).days / tot))


def card(key):
    return st.container(key=f"card_{key}")


def head(title, sub=""):
    st.markdown(f'<div class="ct">{title}</div><div class="cs">{sub}</div>', unsafe_allow_html=True)


def base(fig, h):
    fig.update_layout(height=h, margin=dict(l=4, r=4, t=6, b=4), paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", showlegend=False,
                      font=dict(family="Plus Jakarta Sans, sans-serif", color=C["mu"], size=11.5),
                      hoverlabel=dict(bgcolor=C["solid"], font_color=C["ink"], bordercolor=C["line"]))
    ax = dict(gridcolor=C["grid"], zeroline=False, linecolor=C["grid"], showline=False,
              tickfont=dict(color=C["mu"]), automargin=True)
    fig.update_xaxes(**ax, showgrid=False)
    fig.update_yaxes(**ax)
    fig.update_layout(legend=dict(font=dict(color=C["ink"])))
    return fig


def show(fig):
    st.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False})


def rgba(hex_, a):
    h = hex_.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{a})"


def spark(values, color, h=58):
    fig = go.Figure(go.Scatter(y=values, mode="lines", line=dict(color=color, width=2.4, shape="spline"),
                               fill="tozeroy", fillcolor=rgba(color, .16), hoverinfo="skip"))
    base(fig, h)
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False, range=[0, max(max(values, default=0) * 1.15, 1)])
    return fig


def pill(delta, text):
    cls = "up" if delta > 0 else "down" if delta < 0 else "flat"
    arrow = "▲" if delta > 0 else "▼" if delta < 0 else "•"
    return f'<span class="pill {cls}">{arrow} {escape(text)}</span>'


# ───────────────────────── dados derivados ─────────────────────────
stu = pd.DataFrame(db["studies"], columns=["id", "date", "hours", "topic"])
stu["date"] = pd.to_datetime(stu["date"]).dt.date
stu["hours"] = pd.to_numeric(stu["hours"]).fillna(0)

this_week = week_start(TODAY)


def weeks_back(n):
    return [this_week - dt.timedelta(weeks=i) for i in range(n - 1, -1, -1)]


def hours_in(a, b):
    if stu.empty:
        return 0.0
    return float(stu.loc[(stu["date"] >= a) & (stu["date"] < b), "hours"].sum())


def month_income():
    m = {}
    for r in db["income"]:
        m[r["month"]] = m.get(r["month"], 0) + to_brl(r["amount"], r["cur"])
    return m


def mkey(d):
    return f"{d.year}-{d.month:02d}"


def add_months(d, n):
    y, m = divmod(d.month - 1 + n, 12)
    return dt.date(d.year + y, m + 1, 1)


INC = month_income()
RADAR = storage.load_radar()
db.setdefault("radar", {})
RADAR_PEND = [r for r in RADAR["itens"] if db["radar"].get(r["id"]) not in ("added", "discarded")]

# ───────────────────────── Trailhead ─────────────────────────
TH_SLUG = trailhead.slug_from(S.get("trailhead") or storage.secret("TRAILHEAD") or "")


@st.cache_data(ttl=3 * 3600, show_spinner="Lendo seu perfil do Trailhead…")
def th_fetch(slug):
    return trailhead.fetch(slug)


TH_DB = db.setdefault("trailhead", {})
TH_DB.setdefault("hist", {})
TH_DB.setdefault("auto", [])
TH, TH_ERR, TH_STALE = None, "", False
if TH_SLUG:
    try:
        TH = th_fetch(TH_SLUG)
    except trailhead.TrailheadError as e:
        TH_ERR = str(e)
        if TH_DB.get("last") and TH_DB.get("slug") == TH_SLUG:
            TH, TH_STALE = TH_DB["last"], True
if TH and not TH_STALE:
    _chg = False
    _snap = {k: TH[k] for k in ("points", "badges", "superbadges", "trails", "rank")}
    _snap["certs"] = sum(not c["expired"] for c in TH["certs"])
    if TH_DB["hist"].get(TODAY.isoformat()) != _snap:
        TH_DB["hist"][TODAY.isoformat()] = _snap
        _chg = True
    if TH_DB.get("last") != TH or TH_DB.get("slug") != TH_SLUG:
        TH_DB["last"], TH_DB["slug"] = TH, TH_SLUG
        _chg = True
    TH_DB["checked"] = TODAY.isoformat()
    _found = {"f0-2": TODAY.isoformat(), **trailhead.matches(TH)}   # perfil lido = perfil público
    for _item, _when in _found.items():
        if _item in TH_DB["auto"]:
            continue   # já marcado uma vez: se você desmarcou, fica desmarcado
        TH_DB["auto"].append(_item)
        if not db["progress"].get(_item, {}).get("done"):
            db["progress"][_item] = {"done": True, "at": _when or TODAY.isoformat(), "src": "trailhead"}
        _chg = True
    if _chg:
        persist()
GOAL = float(S["goal"])
total_items = len(ALL_ITEMS)
done_items = sum(done(i[1]) for i in ALL_ITEMS)
cur_phase = next((p for p in PHASES if p["inicio"] <= TODAY <= p["fim"]), None) \
    or next((p for p in PHASES if phase_pct(p) < 100), PHASES[-1])
days_left = (DEADLINE - TODAY).days

# ───────────────────────── cabeçalho ─────────────────────────
h1, h2, h3 = st.columns([3.2, 3.6, 3.2], vertical_alignment="center")
with h1:
    st.markdown(
        '<div class="brand"><div class="logo"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v18M5 7h11l3 3-3 3H5z"/></svg></div>'
        '<div><b>Rumo Salesforce</b><span>Química → Salesforce Developer · painel de transição</span></div></div>',
        unsafe_allow_html=True)
with h2:
    PERIODOS = {"4 semanas": 4, "12 semanas": 12, "26 semanas": 26, "Tudo": None}
    per = st.segmented_control("Período", list(PERIODOS), default="12 semanas", key="per",
                               label_visibility="collapsed") or "12 semanas"
with h3:
    a, b = st.columns([3, 1.3], vertical_alignment="center")
    a.markdown(f'<div class="meta-top"><b>{done_items}/{total_items}</b> itens · <b>{num(stu["hours"].sum(), 1)}h</b> estudadas<br>'
               f'hoje {TODAY:%d/%m/%Y} · <b>{days_left}</b> dias até 23/09/2027 · '
               f'{"salvo no Supabase" if BACKEND == "supabase" else "salvo neste computador"}'
               + (f'<br>Trailhead: <b>{escape(TH["rank"])}</b> · <b>{num(TH["points"])}</b> pts · <b>{TH["badges"]}</b> badges'
                  if TH else "") + '</div>', unsafe_allow_html=True)

    def _theme():
        S["dark"] = st.session_state.dark
        persist()
    b.toggle("Escuro", key="dark", on_change=_theme)

n_weeks = PERIODOS[per] or max(4, (this_week - week_start(INICIO)).days // 7 + 1)
WEEKS = weeks_back(n_weeks)
WEEK_H = [hours_in(w, w + dt.timedelta(days=7)) for w in WEEKS]

# ───────────────────────── insights ─────────────────────────
last4 = sum(hours_in(w, w + dt.timedelta(days=7)) for w in weeks_back(4))
next_item = next(((p, k) for p in PHASES for k in p["itens"] if not done(k[0])), None)
cur_mk = mkey(TODAY)
extra_now = INC.get(cur_mk, 0)

i1, i2, i3 = st.columns(3)
with i1, card("ins1"):
    st.markdown(f'<div class="ins"><i style="background:{rgba(C["cyan"], .15)};color:{C["cyan"]}">↗</i><div>'
                f'Nas últimas 4 semanas você estudou <b>{num(last4, 1)}h</b>, '
                f'<b>{num(100 * last4 / (4 * GOAL) if GOAL else 0)}%</b> da meta de {num(4 * GOAL)}h. '
                f'Semana atual: <b>{num(WEEK_H[-1], 1)}h</b> de {num(GOAL)}h.</div></div>', unsafe_allow_html=True)
with i2, card("ins2"):
    nxt = f'Próximo item: <b>{escape(next_item[1][1])}</b>.' if next_item else "Todos os itens concluídos."
    st.markdown(f'<div class="ins"><i style="background:{rgba(C["lime"], .15)};color:{C["lime"]}">✓</i><div>'
                f'Fase <b>{cur_phase["nome"]}</b> está em <b>{num(phase_pct(cur_phase))}%</b> com '
                f'{num(time_pct(cur_phase))}% do prazo corrido. {nxt}</div></div>', unsafe_allow_html=True)
with i3, card("ins3"):
    need = max(0, META_EXTRA - extra_now)
    st.markdown(f'<div class="ins"><i style="background:{rgba(C["pink"], .15)};color:{C["pink"]}">!</i><div>'
                f'Faltam <b>{days_left} dias</b> para a Meta 1. Renda extra em {mlabel(cur_mk)}: <b>{brl(extra_now)}</b>; '
                f'faltam <b>{brl(need)}/mês</b>. Prospecção começa em <b>jun/27</b>.</div></div>', unsafe_allow_html=True)

# ───────────────────────── KPIs ─────────────────────────
weeks8 = weeks_back(8)
done_dates = [dt.date.fromisoformat(v["at"]) for v in db["progress"].values() if v.get("done") and v.get("at")]
cum_done = [sum(d < w + dt.timedelta(days=7) for d in done_dates) for w in weeks8]
done_week = sum(d >= this_week for d in done_dates)
wh8 = [hours_in(w, w + dt.timedelta(days=7)) for w in weeks8]
tot_h = float(stu["hours"].sum())
cum_h = [hours_in(dt.date(2000, 1, 1), w + dt.timedelta(days=7)) for w in weeks8]
weeks_since = max(1, (this_week - week_start(INICIO)).days // 7 + 1)
expected_h = weeks_since * GOAL
months6 = [mkey(add_months(TODAY.replace(day=1), -i)) for i in range(5, -1, -1)]
inc6 = [INC.get(k, 0) for k in months6]
prev_inc = inc6[-2]
active = [o for o in db["opps"] if o["status"] not in ("Fechada", "Perdida")]
new_month = sum(o.get("date", "")[:7] == cur_mk for o in db["opps"])
new_w = [sum(w.isoformat() <= o.get("date", "") < (w + dt.timedelta(days=7)).isoformat() for o in db["opps"]) for w in weeks8]
pct_meta = 100 * extra_now / META_EXTRA

K = st.columns(6)
kpis = [
    ("Itens concluídos", C["cyan"], pill(done_week, f"+{done_week} na semana"), f"{done_items}<small>/{total_items}</small>",
     f"{num(100 * done_items / total_items)}% do plano", cum_done),
    ("Horas nesta semana", C["lime"], pill(wh8[-1] - wh8[-2], f"{wh8[-1] - wh8[-2]:+.1f}h".replace(".", ",")),
     f"{num(wh8[-1], 1)}<small>h</small>", f"meta {num(GOAL)}h · semana passada {num(wh8[-2], 1)}h", wh8),
    ("Horas totais", C["purple"], pill(tot_h - expected_h, f"{tot_h - expected_h:+.0f}h vs ritmo"),
     f"{num(tot_h, 1)}<small>h</small>", f"esperado até agora: {num(expected_h)}h", cum_h),
    ("Renda extra no mês", C["orange"],
     pill(extra_now - prev_inc, (f"{100 * (extra_now - prev_inc) / prev_inc:+.0f}%" if prev_inc else "sem base")),
     f'<small style="margin:0 4px 0 0">R$</small>{num(extra_now)}', f"mês anterior: {brl(prev_inc)}", inc6),
    ("Oportunidades", C["pink"], pill(new_month, f"+{new_month} no mês"), f"{len(active) + len(RADAR_PEND)}",
     f"{len(active)} ativas no funil · {len(RADAR_PEND)} no radar", new_w),
]
for n, (col, (lab, colr, pl, val, sub, series)) in enumerate(zip(K[:5], kpis)):
    with col, card(f"kpi{n}"):
        st.markdown(f'<div class="kh"><span><span class="dot" style="background:{colr};box-shadow:0 0 10px {colr}"></span>{lab}</span>{pl}</div>'
                    f'<div class="kv">{val}</div><div class="ks">{sub}</div>', unsafe_allow_html=True)
        show(spark(series, colr))
with K[5], card("kpimeta"):
    st.markdown(f'<div class="kh"><span><span class="dot" style="background:{C["lime"]};box-shadow:0 0 10px {C["lime"]}"></span>% da Meta 1</span>'
                f'{pill(pct_meta - 100 * prev_inc / META_EXTRA, f"{pct_meta - 100 * prev_inc / META_EXTRA:+.0f} p.p.")}</div>',
                unsafe_allow_html=True)
    deg = 3.6 * min(pct_meta, 100)
    st.markdown(f'<div style="display:flex;align-items:center;gap:8px;margin-top:6px"><div>'
                f'<div class="big-pct">{num(pct_meta)}<span style="font-size:22px">%</span></div>'
                f'<div class="ks">{brl(extra_now)} de {brl(META_EXTRA)}</div></div>'
                f'<div class="ring" style="background:conic-gradient(var(--lime) {deg}deg, var(--track) {deg}deg)"></div></div>',
                unsafe_allow_html=True)

# ───────────────────────── linha 2 ─────────────────────────
r2 = st.columns([1.35, 1.15, 1.1, 1.1])

with r2[0], card("horas"):
    head("Evolução das horas de estudo", f"Horas por semana · {per.lower()} · tracejado = meta semanal")
    x = [f"{w.day:02d}/{MESES[w.month - 1]}" for w in WEEKS]
    fig = go.Figure()
    fig.add_scatter(x=x, y=WEEK_H, mode="lines+markers", line=dict(color=C["cyan"], width=3, shape="spline", smoothing=.6),
                    marker=dict(size=6, color=C["cyan"]), fill="tozeroy", fillcolor=rgba(C["cyan"], .18),
                    hovertemplate="%{x}: %{y:.1f}h<extra></extra>")
    fig.add_scatter(x=x, y=[GOAL] * len(x), mode="lines", line=dict(color=C["pink"], width=2, dash="dash"),
                    hovertemplate="meta %{y}h<extra></extra>")
    base(fig, 280)
    fig.update_yaxes(range=[0, max(WEEK_H + [GOAL]) * 1.2], ticksuffix="h")
    fig.update_xaxes(tickangle=0, nticks=7)
    show(fig)

with r2[1], card("tl"):
    head("Linha do tempo das fases", "Barra clara = duração · barra forte = itens concluídos")
    fig = go.Figure()
    names = [p["nome"] for p in PHASES][::-1]
    ph = PHASES[::-1]
    ms = [((p["fim"] - p["inicio"]).days + 1) * 864e5 for p in ph]
    fig.add_bar(y=names, x=ms, base=[p["inicio"].isoformat() for p in ph], orientation="h",
                marker=dict(color=rgba(C["purple"], .28), line_width=0), width=.62, hoverinfo="skip")
    fig.add_bar(y=names, x=[m * phase_pct(p) / 100 for m, p in zip(ms, ph)], base=[p["inicio"].isoformat() for p in ph],
                orientation="h", marker=dict(color=C["purple"], line_width=0), width=.62,
                customdata=[[p["periodo"], phase_pct(p)] for p in ph],
                hovertemplate="%{y} · %{customdata[0]}<br>%{customdata[1]:.0f}% concluído<extra></extra>")
    for d, colr, txt in [(TODAY, C["cyan"], "hoje"), (DEADLINE, C["lime"], "Meta 1")]:
        fig.add_shape(type="line", x0=d.isoformat(), x1=d.isoformat(), y0=0, y1=1, yref="paper",
                      line=dict(color=colr, width=2, dash="dot"))
        fig.add_annotation(x=d.isoformat(), y=1.04, yref="paper", text=txt, showarrow=False,
                           font=dict(color=colr, size=11))
    base(fig, 280)
    fig.update_layout(barmode="overlay", margin=dict(t=22))
    fig.update_xaxes(type="date", tickformat="%b/%y", dtick="M3", range=["2026-12-01", "2028-07-15"])
    fig.update_yaxes(showgrid=False)
    show(fig)

with r2[2], card("fases"):
    head("Progresso × tempo por fase", "Concluído vs. prazo já corrido · ciano atrás do verde = atrasado")
    fig = go.Figure()
    names = [p["nome"] for p in PHASES][::-1]
    fig.add_bar(y=names, x=[phase_pct(p) for p in PHASES][::-1], orientation="h", name="Concluído",
                marker=dict(color=C["cyan"], line_width=0), texttemplate="%{x:.0f}%", textposition="outside",
                textfont=dict(color=C["ink"], size=11), hovertemplate="%{y}: %{x:.0f}% concluído<extra></extra>")
    fig.add_bar(y=names, x=[time_pct(p) for p in PHASES][::-1], orientation="h", name="Prazo corrido",
                marker=dict(color=C["lime"], line_width=0), texttemplate="%{x:.0f}%", textposition="outside",
                textfont=dict(color=C["lime"], size=11), hovertemplate="%{y}: %{x:.0f}% do prazo<extra></extra>")
    base(fig, 280)
    fig.update_layout(barmode="group", bargap=.35, bargroupgap=.12, showlegend=True, margin=dict(t=34),
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(size=11)))
    fig.update_xaxes(range=[0, 118], showticklabels=False, showgrid=False)
    fig.update_yaxes(showgrid=False)
    show(fig)

with r2[3], card("funil"):
    head("Funil de oportunidades", "Do radar de vagas até o contrato · por tipo")
    if db["opps"] or RADAR_PEND:
        fig = go.Figure()
        stages = ["No radar"] + STATUS
        fig.add_bar(y=stages[::-1], x=[0] * len(STATUS) + [len(RADAR_PEND)], orientation="h", name="Radar",
                    marker=dict(color=C["purple"], line_width=0), hovertemplate="No radar: %{x}<extra></extra>")
        palette = [C["cyan"], C["pink"], C["orange"], C["lime"]]
        for t, colr in zip(TIPOS, palette):
            fig.add_bar(y=stages[::-1], x=[sum(o["status"] == s and o["kind"] == t for o in db["opps"]) for s in stages[::-1]],
                        orientation="h", name=t, marker=dict(color=colr, line_width=0),
                        hovertemplate=f"{t} · %{{y}}: %{{x}}<extra></extra>")
        base(fig, 280)
        fig.update_layout(barmode="stack", bargap=.38, showlegend=True, margin=dict(t=48),
                          legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(size=10.5)))
        fig.update_xaxes(dtick=max(1, round(max(len(RADAR_PEND), 1) / 5)))
        fig.update_yaxes(showgrid=False)
        show(fig)
    else:
        st.markdown('<div class="empty" style="padding:90px 0">Nenhuma oportunidade ainda.<br>Veja a aba Radar de vagas.</div>',
                    unsafe_allow_html=True)

# ───────────────────────── linha 3 ─────────────────────────
r3 = st.columns([1, 1.25, 1.45, 1.3])

with r3[0], card("metafase"):
    head("Meta × realizado por fase", "Traço = onde você deveria estar pelo calendário")
    html = ""
    for p in PHASES:
        c, t = phase_pct(p), time_pct(p)
        status = "ok" if c >= t else "warn"
        html += (f'<div class="nb"><div class="r"><span>{p["nome"]}</span><span>{num(c)}%</span></div>'
                 f'<div class="t"><i style="width:{c}%"></i><s style="left:{t}%"></s></div>'
                 f'<small>{p["periodo"]} · esperado <span class="{status}">{num(t)}%</span></small></div>')
    st.markdown(html, unsafe_allow_html=True)

with r3[1], card("heat"):
    hw = WEEKS[-12:] if len(WEEKS) > 12 else WEEKS
    head("Estudo por dia e semana", f"Horas em cada dia · últimas {len(hw)} semanas")
    z = [[hours_in(w + dt.timedelta(days=i), w + dt.timedelta(days=i + 1)) for w in hw] for i in range(7)]
    fig = go.Figure(go.Heatmap(
        z=z, x=[f"{w.day:02d}/{w.month:02d}" for w in hw], y=DIAS, xgap=3, ygap=3, showscale=False,
        colorscale=[[0, C["heat0"]], [.35, C["blue"]], [.7, C["purple"]], [1, C["pink"]]], zmin=0, zmax=max(3, max(map(max, z))),
        text=[[num(v, 1) if v else "" for v in row] for row in z], texttemplate="%{text}",
        textfont=dict(size=10, color="#ffffff"), hovertemplate="%{y} %{x}: %{z:.1f}h<extra></extra>"))
    base(fig, 330)
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_xaxes(showgrid=False, tickangle=0, tickfont=dict(size=10),
                     tickvals=[f"{w.day:02d}/{w.month:02d}" for w in hw][::3])
    show(fig)

with r3[2], card("prox"):
    head("Próximos itens do plano", "Em ordem, com o prazo da fase")
    open_items = [(p, k) for p in PHASES for k in p["itens"] if not done(k[0])][:7]
    if open_items:
        rows = ""
        for i, (p, k) in enumerate(open_items, 1):
            dl = (p["fim"] - TODAY).days
            cls = "warn" if dl < 14 else "ok" if dl > 45 else ""
            rows += (f'<tr><td class="tag">{i}</td><td class="it" title="{escape(k[1])}">{escape(k[1])}<br><span class="tag">{p["nome"]}</span></td>'
                     f'<td class="n"><span class="hl">{p["fim"]:%d/%m/%y}</span></td><td class="n {cls}">{dl}d</td></tr>')
        st.markdown(f'<table class="tb"><thead><tr><th>#</th><th>Item</th><th style="text-align:right">Prazo</th>'
                    f'<th style="text-align:right">Faltam</th></tr></thead><tbody>{rows}</tbody></table>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="empty">Plano completo.</div>', unsafe_allow_html=True)

with r3[3], card("renda"):
    head("Renda extra por mês", f"Em reais · tracejado = meta de {brl(META_EXTRA)}")
    keys = sorted(INC)
    start = min([dt.date(2027, 1, 1)] + [dt.date.fromisoformat(k + "-01") for k in keys])
    end = max([dt.date(2027, 12, 1)] + [dt.date.fromisoformat(k + "-01") for k in keys])
    months = []
    d = start
    while d <= end:
        months.append(mkey(d))
        d = add_months(d, 1)
    vals = [INC.get(k, 0) for k in months]
    fig = go.Figure()
    fig.add_bar(x=[mlabel(k) for k in months], y=vals,
                marker=dict(color=[C["lime"] if v >= META_EXTRA else C["cyan"] for v in vals], line_width=0),
                hovertemplate="%{x}: R$ %{y:,.0f}<extra></extra>")
    fig.add_scatter(x=[mlabel(k) for k in months], y=[META_EXTRA] * len(months), mode="lines",
                    line=dict(color=C["pink"], dash="dash", width=2), hoverinfo="skip")
    base(fig, 330)
    fig.update_xaxes(tickangle=-40, tickfont=dict(size=10))
    fig.update_yaxes(range=[0, max(7000, max(vals, default=0) * 1.15)], tickprefix="R$ ", separatethousands=True)
    fig.update_layout(bargap=.35, separators=",.")
    show(fig)

# ───────────────────────── abas de edição ─────────────────────────
st.write("")
tabs = st.tabs(["Plano", "Registrar estudo", "Oportunidades", "Radar de vagas", "Renda e câmbio", "Regras e riscos",
                 "Trailhead"])


def new_id():
    return uuid.uuid4().hex[:10]


with tabs[0]:
    st.caption(f"Ritmo-base: 1h30 por dia útil + 4h no sábado (≈ {num(GOAL)}h/semana). Marque cada item ao concluir.")

    def _toggle(item_id):
        db["progress"][item_id] = {"done": st.session_state[f"chk_{item_id}"], "at": TODAY.isoformat()}
        persist()

    for p in PHASES:
        with st.expander(f"{p['nome']} · {p['periodo']} · {num(phase_pct(p))}%", expanded=p is cur_phase):
            st.caption(p["objetivo"])
            cols = st.columns(2)
            for i, (iid, txt, tip) in enumerate(p["itens"]):
                cols[i % 2].checkbox(txt, value=done(iid), key=f"chk_{iid}", help=tip or None,
                                     on_change=_toggle, args=(iid,))

with tabs[1]:
    a, b = st.columns([1, 1.4])
    with a, st.form("f_estudo", clear_on_submit=True):
        st.markdown('<div class="ct">Nova sessão</div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        d = c1.date_input("Data", value=TODAY, format="DD/MM/YYYY")
        h = c2.number_input("Horas", min_value=0.25, max_value=16.0, value=1.5, step=0.25)
        t = st.text_input("O que estudou", placeholder="ex.: Trailhead, Apex Triggers")
        if st.form_submit_button("Salvar sessão", width="stretch"):
            if t.strip():
                db["studies"].append({"id": new_id(), "date": d.isoformat(), "hours": float(h), "topic": t.strip()})
                persist()
                st.rerun()
            else:
                st.warning("Descreva o que estudou.")
    with b:
        recent = sorted(db["studies"], key=lambda s: s["date"], reverse=True)[:15]
        if recent:
            rows = "".join(f'<tr><td>{dt.date.fromisoformat(s["date"]):%d/%m/%Y}</td><td class="n">{num(s["hours"], 2)}h</td>'
                           f'<td>{escape(s["topic"])}</td></tr>' for s in recent)
            st.markdown(f'<table class="tb"><thead><tr><th>Data</th><th style="text-align:right">Horas</th><th>Tema</th></tr></thead>'
                        f'<tbody>{rows}</tbody></table>', unsafe_allow_html=True)
            opts = {s["id"]: f'{s["date"]} · {s["hours"]}h · {s["topic"]}' for s in recent}
            c1, c2 = st.columns([3, 1], vertical_alignment="bottom")
            sel = c1.selectbox("Apagar sessão", list(opts), format_func=opts.get, key="del_s")
            if c2.button("Apagar", key="b_del_s", width="stretch"):
                db["studies"] = [s for s in db["studies"] if s["id"] != sel]
                persist()
                st.rerun()
        else:
            st.markdown('<div class="empty">Nenhuma sessão ainda. Registre a primeira hoje.</div>', unsafe_allow_html=True)

def radar_kind(tipo):
    if "Freelance" in tipo or "Formação" in tipo:
        return "Freelance"
    if "Internacional" in tipo:
        return "Internacional"
    if tipo.startswith("PJ"):
        return "PJ meio período"
    return "CLT"


def _radar(rid, action):
    db["radar"][rid] = action
    if action == "added":
        r = next(x for x in RADAR["itens"] if x["id"] == rid)
        db["opps"].append({"id": new_id(), "company": r["empresa"], "kind": radar_kind(r["tipo"]), "cur": r["moeda"],
                           "value": 0.0, "link": r["url"], "notes": f'{r["titulo"]} · radar ({r["fonte"]})',
                           "status": "Mapeada", "date": TODAY.isoformat(), "radar_id": rid})
    persist()


def _undo(rid):
    if db["radar"].pop(rid, None) == "added":
        db["opps"] = [o for o in db["opps"] if o.get("radar_id") != rid]
    persist()


def _add_many():
    for rid in st.session_state.get("rad_pick", []):
        if rid not in db["radar"]:
            _radar(rid, "added")
    st.session_state.rad_pick = []


with tabs[2]:
    a, b = st.columns([1, 1.6])
    with a, st.form("f_opp", clear_on_submit=True):
        st.markdown('<div class="ct">Nova oportunidade</div>', unsafe_allow_html=True)
        co = st.text_input("Empresa ou cliente")
        c1, c2, c3 = st.columns(3)
        kind = c1.selectbox("Tipo", TIPOS)
        cur = c2.selectbox("Moeda", MOEDAS)
        val = c3.number_input("Valor mensal", min_value=0.0, step=100.0)
        link = st.text_input("Link da vaga", placeholder="https://")
        notes = st.text_input("Notas")
        if st.form_submit_button("Adicionar", width="stretch"):
            if co.strip():
                db["opps"].append({"id": new_id(), "company": co.strip(), "kind": kind, "cur": cur, "value": float(val),
                                   "link": link.strip(), "notes": notes.strip(), "status": "Mapeada",
                                   "date": TODAY.isoformat()})
                persist()
                st.rerun()
            else:
                st.warning("Informe a empresa ou cliente.")
    with b:
        ops = sorted(db["opps"], key=lambda o: o["date"], reverse=True)
        if ops:
            rows = ""
            for o in ops:
                name = escape(o["company"])
                if o.get("link", "").startswith("https://"):
                    name = f'<a href="{escape(o["link"])}" target="_blank" style="color:inherit">{name}</a>'
                val_txt = f'{o["cur"]} {num(o["value"])}' if o["value"] else ""
                rows += (f'<tr><td>{name}<br><span class="tag">{escape(o["kind"])}</span></td><td class="n">{escape(val_txt)}</td>'
                         f'<td><span class="hl">{escape(o["status"])}</span></td><td class="tag">{escape(o.get("notes", ""))}</td></tr>')
            st.markdown(f'<table class="tb"><thead><tr><th>Empresa</th><th style="text-align:right">Valor/mês</th><th>Etapa</th>'
                        f'<th>Notas</th></tr></thead><tbody>{rows}</tbody></table>', unsafe_allow_html=True)
            opts = {o["id"]: f'{o["company"]} · {o["kind"]}' for o in ops}
            c1, c2, c3, c4 = st.columns([2.2, 1.4, 1, 1], vertical_alignment="bottom")
            sel = c1.selectbox("Oportunidade", list(opts), format_func=opts.get, key="sel_o")
            cur_o = next(o for o in ops if o["id"] == sel)
            new_st = c2.selectbox("Etapa", STATUS, index=STATUS.index(cur_o["status"]), key=f"st_{sel}")
            if c3.button("Atualizar", key="b_up_o", width="stretch"):
                cur_o["status"] = new_st
                persist()
                st.rerun()
            if c4.button("Apagar", key="b_del_o", width="stretch"):
                db["opps"] = [o for o in db["opps"] if o["id"] != sel]
                persist()
                st.rerun()
        else:
            st.markdown('<div class="empty">Nenhuma oportunidade no funil ainda. Escolha abaixo as vagas do radar que quer acompanhar.</div>',
                        unsafe_allow_html=True)

    if RADAR_PEND:
        with card("opp_radar"):
            head(f"{len(RADAR_PEND)} vagas do radar esperando avaliação",
                 "Encontradas a partir do seu currículo · marque as que quer acompanhar e adicione ao funil")
            pend = sorted(RADAR_PEND, key=lambda r: -r["score"])
            rows = "".join(
                f'<tr><td class="n"><span class="hl">{r["score"]}</span></td>'
                f'<td><a href="{escape(r["url"])}" target="_blank" style="color:inherit">{escape(r["titulo"])} ↗</a><br>'
                f'<span class="tag">{escape(r["empresa"])} · {escape(r["trilha"])} · {escape(r["tipo"])}</span></td>'
                f'<td class="tag">{escape(r["pagamento"])}</td></tr>' for r in pend)
            st.markdown(f'<table class="tb"><thead><tr><th>Nota</th><th>Vaga</th><th>Pagamento</th></tr></thead>'
                        f'<tbody>{rows}</tbody></table>', unsafe_allow_html=True)
            labels = {r["id"]: f'{r["score"]} · {r["titulo"]} ({r["empresa"]})' for r in pend}
            c1, c2 = st.columns([4, 1], vertical_alignment="bottom")
            c1.multiselect("Adicionar ao funil", list(labels), format_func=labels.get, key="rad_pick",
                           placeholder="Escolha uma ou mais vagas")
            c2.button("Adicionar", key="b_rad_pick", on_click=_add_many, type="primary", width="stretch")

with tabs[3]:
    TRILHA_COR = {"Ponte rápida": C["lime"], "Dados e BI": C["cyan"], "Salesforce": C["blue"],
                  "Salesforce + Dados": C["purple"]}
    top_a, top_b = st.columns([1.6, 1], vertical_alignment="top")
    with top_a, card("rperfil"):
        head("Seu perfil, lido do currículo", f"Radar atualizado em {RADAR.get('atualizado') or '—'} · "
                                               "peça ao Claude para buscar de novo quando quiser")
        tags = "".join(f'<span class="chip">{escape(t)}</span>' for t in RADAR["perfil"]["tags"])
        st.markdown(f'<div class="cs" style="font-size:13.5px;color:var(--ink)">{escape(RADAR["perfil"]["resumo"])}</div>'
                    f'<div class="chips">{tags}</div>', unsafe_allow_html=True)
    with top_b, card("rresumo"):
        head("Radar em números")
        by = {}
        for r in RADAR_PEND:
            by[r["trilha"]] = by.get(r["trilha"], 0) + 1
        added = sum(v == "added" for v in db["radar"].values())
        html = "".join(f'<div class="nb"><div class="r"><span>{escape(k)}</span><span style="color:{TRILHA_COR.get(k, C["cyan"])}">{v}</span></div>'
                       f'<div class="t"><i style="width:{100 * v / max(by.values())}%;background:{TRILHA_COR.get(k, C["cyan"])};box-shadow:none"></i></div></div>'
                       for k, v in sorted(by.items(), key=lambda x: -x[1]))
        st.markdown(html + f'<div class="ks" style="margin-top:8px">{len(RADAR_PEND)} vagas a avaliar · {added} já no funil</div>',
                    unsafe_allow_html=True)

    f1, f2, f3 = st.columns([2, 1.2, 1], vertical_alignment="bottom")
    trilhas = list(dict.fromkeys(r["trilha"] for r in RADAR["itens"]))
    sel_t = f1.multiselect("Trilhas", trilhas, default=trilhas, key="rad_t")
    min_s = f2.slider("Aderência mínima", 0, 100, 40, step=5, key="rad_s")
    show_all = f3.toggle("Mostrar já avaliadas", key="rad_all")

    items = [r for r in RADAR["itens"] if r["trilha"] in sel_t and r["score"] >= min_s
             and (show_all or r in RADAR_PEND)]
    items.sort(key=lambda r: -r["score"])
    if not items:
        st.markdown('<div class="empty">Nenhuma vaga com esses filtros.</div>', unsafe_allow_html=True)
    cols = st.columns(2)
    for i, r in enumerate(items):
        colr = TRILHA_COR.get(r["trilha"], C["cyan"])
        stt = db["radar"].get(r["id"])
        with cols[i % 2], card(f"rad_{r['id']}"):
            st.markdown(
                f'<div class="rh"><div><div class="ct">{escape(r["titulo"])}</div>'
                f'<div class="cs">{escape(r["empresa"])} · via {escape(r["fonte"])}</div></div>'
                f'<div class="score" style="--c:{colr};background:conic-gradient({colr} {3.6 * r["score"]}deg, var(--track) 0)"><b>{r["score"]}</b></div></div>'
                f'<div class="chips"><span class="chip" style="color:{colr};border-color:{colr}">{escape(r["trilha"])}</span>'
                f'<span class="chip">{escape(r["tipo"])}</span><span class="chip">{escape(r["pagamento"])}</span>'
                + (f'<span class="chip" style="color:var(--lime)">no funil</span>' if stt == "added" else "")
                + (f'<span class="chip" style="color:var(--pink)">descartada</span>' if stt == "discarded" else "")
                + f'</div><div class="why"><b>Por que combina:</b> {escape(r["porque"])}<br>'
                f'<b>O que falta:</b> {escape(r["falta"])}</div>', unsafe_allow_html=True)
            b1, b2, b3 = st.columns([1.2, 1.3, 1])
            b1.link_button("Abrir vaga ↗", r["url"], width="stretch")
            if stt:
                b2.button("Desfazer", key=f"ru_{r['id']}", on_click=_undo, args=(r["id"],), width="stretch")
            else:
                b2.button("Adicionar ao funil", key=f"ra_{r['id']}", on_click=_radar, args=(r["id"], "added"),
                          width="stretch", type="primary")
                b3.button("Descartar", key=f"rd_{r['id']}", on_click=_radar, args=(r["id"], "discarded"),
                          width="stretch")

    with card("buscas"):
        head("Buscas salvas", "Abrem a busca já filtrada no LinkedIn e em outras bases · resultados da última semana quando possível")
        bc = st.columns(3)
        for i, b in enumerate(RADAR["buscas"]):
            bc[i % 3].link_button(b["nome"], b["url"], width="stretch")
    st.caption("Os links vieram de buscas na web em agregadores e nos próprios sites. Vagas fecham rápido: "
               "confira data e requisitos no anúncio antes de se candidatar.")

with tabs[4]:
    a, b, c = st.columns([1, 1.2, 1])
    with a, st.form("f_renda", clear_on_submit=True):
        st.markdown('<div class="ct">Lançar recebimento</div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        md = c1.date_input("Mês (qualquer dia)", value=TODAY, format="DD/MM/YYYY")
        rc = c2.selectbox("Moeda", MOEDAS, key="rc")
        src = st.text_input("Fonte", placeholder="ex.: freela Upwork")
        amt = st.number_input("Valor", min_value=0.0, step=100.0)
        if st.form_submit_button("Lançar", width="stretch"):
            if src.strip() and amt > 0:
                db["income"].append({"id": new_id(), "month": mkey(md), "src": src.strip(), "amount": float(amt), "cur": rc})
                persist()
                st.rerun()
            else:
                st.warning("Informe a fonte e um valor maior que zero.")
    with b:
        inc = sorted(db["income"], key=lambda r: r["month"], reverse=True)
        if inc:
            rows = "".join(f'<tr><td>{mlabel(r["month"])}</td><td>{escape(r["src"])}</td><td class="n">{r["cur"]} {num(r["amount"], 2)}</td>'
                           f'<td class="n">{brl(to_brl(r["amount"], r["cur"]))}</td></tr>' for r in inc)
            st.markdown(f'<table class="tb"><thead><tr><th>Mês</th><th>Fonte</th><th style="text-align:right">Valor</th>'
                        f'<th style="text-align:right">Em R$</th></tr></thead><tbody>{rows}</tbody></table>', unsafe_allow_html=True)
            opts = {r["id"]: f'{mlabel(r["month"])} · {r["src"]} · {r["cur"]} {r["amount"]}' for r in inc}
            c1, c2 = st.columns([3, 1], vertical_alignment="bottom")
            sel = c1.selectbox("Apagar lançamento", list(opts), format_func=opts.get, key="del_r")
            if c2.button("Apagar", key="b_del_r", width="stretch"):
                db["income"] = [r for r in db["income"] if r["id"] != sel]
                persist()
                st.rerun()
        else:
            st.markdown('<div class="empty">Nenhum recebimento lançado ainda.</div>', unsafe_allow_html=True)
    with c, card("cambio"):
        head("Câmbio, metas e valor/hora")

        def _set(field):
            S[field] = float(st.session_state[f"set_{field}"])
            persist()
        c1, c2, c3 = st.columns(3)
        c1.number_input("US$ em R$", min_value=0.01, value=float(S["usd"]), step=0.05, key="set_usd", on_change=_set, args=("usd",))
        c2.number_input("€ em R$", min_value=0.01, value=float(S["eur"]), step=0.05, key="set_eur", on_change=_set, args=("eur",))
        c3.number_input("Meta h/sem", min_value=1.0, value=float(S["goal"]), step=0.5, key="set_goal", on_change=_set, args=("goal",))
        st.markdown(f'<div class="cs">Meta 2 hoje equivale a <b>{brl(META_EXTERIOR * float(S["usd"]))}</b> (US$) ou '
                    f'<b>{brl(META_EXTERIOR * float(S["eur"]))}</b> (€) por mês. Renda total com a Meta 1: '
                    f'<b>{brl(SALARIO_ATUAL + META_EXTRA)}</b>.</div>', unsafe_allow_html=True)
        hrs = st.slider("Horas por semana disponíveis fora do emprego", 5, 30, 15)
        st.markdown(f'<div class="big-pct" style="font-size:40px">R$ {META_EXTRA / (hrs * 4.33):.0f}/h</div>'
                    f'<div class="ks">para chegar a {brl(META_EXTRA)} com {hrs}h por semana (≈ {hrs * 4.33:.0f}h/mês)</div>',
                    unsafe_allow_html=True)

with tabs[5]:
    a, b = st.columns(2)
    a.markdown("""
#### Regra de saída do emprego atual
- Renda em dólar ou euro de pelo menos **5.000 por 3 meses seguidos**.
- **Reserva de emergência de 6 meses** de custo de vida.
- CNPJ e contabilidade prontos para receber do exterior.
- Até lá: os dois trabalhos em paralelo. Não pedir demissão para estudar.

#### Sua vantagem de químico
- Raciocínio lógico, método e estruturação de dados: Apex e SOQL viram ferramenta nova, não forma nova de pensar.
- Domínio raro: laboratório, qualidade, indústria e regulação. Use isso no portfólio e mire em nichos como **Life Sciences Cloud** e **Manufacturing Cloud**.
- Escrita técnica (laudos, relatórios) é base para documentação e READMEs em inglês.
""")
    b.markdown("""
#### Riscos e como reduzir
- **Contrato atual:** cláusula de exclusividade pode impedir o 2º trabalho. Verificar na fase 0.
- **Conta das horas:** R$ 5.000 a R$ 50/h são 100h/mês, ≈ 23h por semana além do emprego. A Meta 1 depende de um contrato PJ fixo ou de valor/hora maior, não de freelas pequenos.
- **Primeiro contrato demora:** prospectar a partir de junho, junto com a PD1.
- **Plano B:** se em agosto o funil estiver fraco, abrir renda com química (aulas, consultoria técnica).
- **Esgotamento:** 1 dia por semana sem estudo. Constância por 9 meses vale mais que picos.

<span style="color:var(--mu);font-size:12px">Nomes de certificações, preços (≈ US$ 200 por exame) e regras mudam: confira no site oficial da Salesforce antes de agendar.</span>
""", unsafe_allow_html=True)


# ───────────────────────── aba Trailhead ─────────────────────────
def _th_slug():
    S["trailhead"] = trailhead.slug_from(st.session_state.get("th_link", ""))
    th_fetch.clear()
    persist()


def _th_refresh():
    th_fetch.clear()


with tabs[6]:
    if not TH_SLUG:
        with card("th_setup"):
            head("Conectar seu perfil do Trailhead",
                 "Cole o link do seu perfil público. Não precisa de senha: o painel só lê o que o perfil já mostra.")
            c1, c2 = st.columns([4, 1], vertical_alignment="bottom")
            c1.text_input("Link do perfil", key="th_link", placeholder="https://www.salesforce.com/trailblazer/seu-usuario")
            c2.button("Conectar", key="b_th", on_click=_th_slug, type="primary", width="stretch")
    else:
        if TH_ERR:
            st.warning(f"Não consegui ler o Trailhead agora ({TH_ERR})."
                       + (" Mostrando a última leitura salva." if TH_STALE else ""))
        if TH:
            hist = TH_DB["hist"]
            dates = sorted(hist)
            prev = next((hist[d] for d in reversed(dates) if d <= (TODAY - dt.timedelta(days=7)).isoformat()),
                        hist[dates[0]] if dates else None)
            active_c = [c for c in TH["certs"] if not c["expired"]]

            def _delta(k):
                return TH[k] - (prev or {}).get(k, TH[k])

            K2 = st.columns(5)
            nxt = ""
            if TH.get("next_rank"):
                fp = max(0, (TH.get("next_points") or 0) - TH["points"])
                fb = max(0, (TH.get("next_badges") or 0) - TH["badges"])
                nxt = f"→ {escape(TH['next_rank'])}: faltam {num(fp)} pts · {fb} badges"
            boxes = [
                ("Rank", C["cyan"], "", escape(TH["rank"] or "—"), nxt or "rank máximo"),
                ("Pontos", C["lime"], pill(_delta("points"), f"+{num(_delta('points'))} em 7 dias"),
                 num(TH["points"]), "pontos acumulados"),
                ("Badges", C["purple"], pill(_delta("badges"), f"+{_delta('badges')} em 7 dias"),
                 str(TH["badges"]), f"{TH['trails']} trilhas concluídas"),
                ("Superbadges", C["orange"], "", str(TH["superbadges"]), "meta da fase Código: 2"),
                ("Certificações", C["pink"], "", str(len(active_c)), "ativas · Admin até mar, PD1 até jun"),
            ]
            for n, (col, (lab, colr, pl, val, sub)) in enumerate(zip(K2, boxes)):
                with col, card(f"th_k{n}"):
                    st.markdown(f'<div class="kh"><span><span class="dot" style="background:{colr};box-shadow:0 0 10px {colr}"></span>{lab}</span>{pl}</div>'
                                f'<div class="kv">{val}</div><div class="ks">{sub}</div>', unsafe_allow_html=True)

            a, b = st.columns([1.4, 1])
            with a, card("th_evo"):
                head("Evolução no Trailhead", "Uma leitura por dia, salva automaticamente quando você abre o painel")
                if len(dates) < 2:
                    st.markdown('<div class="empty">O gráfico começa a aparecer a partir do segundo dia de leitura.</div>',
                                unsafe_allow_html=True)
                else:
                    xs = [dt.date.fromisoformat(d) for d in dates]
                    fig = go.Figure()
                    fig.add_trace(go.Scatter(x=xs, y=[hist[d]["points"] for d in dates], name="Pontos", mode="lines+markers",
                                             line=dict(color=C["lime"], width=2.4), fill="tozeroy", fillcolor=rgba(C["lime"], .12)))
                    fig.add_trace(go.Scatter(x=xs, y=[hist[d]["badges"] for d in dates], name="Badges", mode="lines+markers",
                                             line=dict(color=C["purple"], width=2.4), yaxis="y2"))
                    base(fig, 260)
                    fig.update_layout(showlegend=True, legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
                                      margin=dict(t=30, r=8),
                                      yaxis2=dict(overlaying="y", side="right", showgrid=False, rangemode="tozero",
                                                  tickfont=dict(color=C["purple"]), automargin=True))
                    fig.update_yaxes(rangemode="tozero")
                    show(fig)
            with b, card("th_plano"):
                head("Itens do plano que o Trailhead marca sozinho", "Marca uma vez; se você desmarcar, fica desmarcado")
                found = {"f0-2": "", **trailhead.matches(TH)}
                texts = {i[1]: i[2] for i in ALL_ITEMS}
                ids = ["f0-2"] + list(trailhead.RULES)
                ok_mark, no_mark = '<span style="color:var(--lime)">✓</span>', '<span class="tag">·</span>'
                rows = "".join(f'<tr><td>{ok_mark if i in found else no_mark}</td>'
                               f'<td class="it">{escape(texts.get(i, i))}</td></tr>' for i in ids)
                st.markdown(f'<table class="tb"><tbody>{rows}</tbody></table>', unsafe_allow_html=True)

            a, b = st.columns([1.4, 1])
            with a, card("th_badges"):
                head("Badges", f"{len(TH['awards'])} no perfil · os mais recentes primeiro")
                if TH["awards"]:
                    rows = "".join(
                        f'<tr><td class="it">' + (f'<a href="{escape(w["url"])}" target="_blank" style="color:inherit">{escape(w["title"])} ↗</a>' if w["url"]
                                                  else escape(w["title"]))
                        + f'</td><td class="tag">{"superbadge" if w["type"] == "SUPERBADGE" else w["type"].lower()}</td></tr>'
                        for w in TH["awards"][:40])
                    st.markdown(f'<table class="tb"><tbody>{rows}</tbody></table>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="empty">Nenhum badge ainda. Comece pela trilha Admin Beginner.</div>',
                                unsafe_allow_html=True)
                    st.link_button("Abrir a trilha Admin Beginner ↗",
                                   "https://trailhead.salesforce.com/content/learn/trails/force_com_admin_beginner")
            with b, card("th_certs"):
                head("Certificações")
                if TH["certs"]:
                    rows = "".join(f'<tr><td class="it">{escape(c["title"])}</td><td class="tag">{escape(c["status"])}</td>'
                                   f'<td class="n tag">{escape(c["date"])}</td></tr>' for c in TH["certs"])
                    st.markdown(f'<table class="tb"><tbody>{rows}</tbody></table>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="empty">Nenhuma ainda. A primeira meta é a Administrator, até 31/03.</div>',
                                unsafe_allow_html=True)

        c1, c2, c3 = st.columns([3, 1, 1], vertical_alignment="bottom")
        c1.caption(f"Perfil: salesforce.com/trailblazer/{escape(TH_SLUG)} · lido de novo a cada 3 horas"
                   + (f" · última leitura salva: {TH_DB.get('checked')}" if TH_DB.get("checked") else ""))
        c2.button("Atualizar agora", key="b_th_ref", on_click=_th_refresh, width="stretch")
        with c3.popover("Trocar perfil", width="stretch"):
            st.text_input("Link do perfil", key="th_link")
            st.button("Salvar", key="b_th2", on_click=_th_slug, type="primary")
