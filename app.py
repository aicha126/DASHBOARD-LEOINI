import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import os, gc, re
import numpy as np
from io import StringIO

# Patch numpy compatibility (numpy 2.x removed np.matrix)
if not hasattr(np, 'matrix'):
    np.matrix = np.ndarray

gc.collect()

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Dashboard Production — Leoni",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Hide Streamlit toolbar (Deploy button + menu)
st.markdown("""
<style>
header[data-testid="stHeader"] {display:none !important;}
#MainMenu {visibility:hidden !important;}
footer {visibility:hidden !important;}
</style>
""", unsafe_allow_html=True)

# ── Global CSS ────────────────────────────────────────────────────────────────
# Leoni Brand Palette:
#   Leoni Blue : #003A8F  (primary)
#   White      : #FFFFFF
#   Light Blue : #4A90E2  (accent)
#   Dark Grey  : #4A4A4A  (text)
st.markdown("""
<style>
/* ---------- Base ---------- */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* Fond principal */
.main .block-container { padding: 1.5rem 2rem; max-width: 100%; background: #F5F7FA; }

/* Sidebar — Leoni Blue */
section[data-testid="stSidebar"] {
    background: #003A8F !important;
    border-right: 1px solid rgba(255,255,255,0.12);
}
section[data-testid="stSidebar"] * { color: rgba(255,255,255,0.85) !important; }
section[data-testid="stSidebar"] .stSelectbox label,
section[data-testid="stSidebar"] .stMultiSelect label { color: rgba(255,255,255,0.55) !important; font-size: 11px !important; text-transform: uppercase; letter-spacing: 0.5px; }

/* ---------- KPI Cards ---------- */
.kpi-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 24px; }
.kpi-card {
    background: #FFFFFF;
    border-radius: 14px;
    padding: 18px 20px;
    border-left: 4px solid #003A8F;
    box-shadow: 0 2px 8px rgba(0,58,143,0.10);
    position: relative;
}
.kpi-label { font-size: 11px; font-weight: 500; color: #4A4A4A; text-transform: uppercase; letter-spacing: 0.6px; margin-bottom: 6px; }
.kpi-value { font-size: 28px; font-weight: 600; color: #003A8F; line-height: 1; }
.kpi-sub { font-size: 12px; margin-top: 5px; }
.kpi-up   { color: #4A90E2; }
.kpi-down { color: #4A4A4A; }
.kpi-warn { color: #4A90E2; }

/* ---------- Section headers ---------- */
.section-header {
    font-size: 13px; font-weight: 600; color: #003A8F;
    letter-spacing: -0.2px; margin-bottom: 14px;
    display: flex; align-items: center; gap: 8px;
}
.section-dot { width: 8px; height: 8px; border-radius: 50%; background: #4A90E2; display: inline-block; }

/* ---------- Status pills ---------- */
.pill { display: inline-flex; align-items: center; padding: 3px 10px; border-radius: 20px; font-size: 11px; font-weight: 600; }
.pill-green  { background: #EBF4FF; color: #003A8F; border: 1px solid #4A90E2; }
.pill-amber  { background: #EBF4FF; color: #4A4A4A; border: 1px solid #4A90E2; }
.pill-red    { background: #F5F7FA; color: #4A4A4A; border: 1px solid #4A90E2; }

/* ---------- Table ---------- */
.styled-table { width: 100%; border-collapse: collapse; font-size: 13px; }
.styled-table th { background: #003A8F; font-size: 11px; font-weight: 600; color: #FFFFFF; text-transform: uppercase; letter-spacing: 0.5px; padding: 10px 14px; border-bottom: 2px solid #4A90E2; }
.styled-table td { padding: 11px 14px; border-bottom: 1px solid #e8eef8; color: #4A4A4A; vertical-align: middle; }
.styled-table tr:hover td { background: #EBF4FF; }

/* ---------- Divider ---------- */
hr { border: none; border-top: 1px solid #e8eef8; margin: 22px 0; }

/* ---------- Upload zone ---------- */
.upload-card {
    background: #EBF4FF;
    border: 2px dashed #4A90E2;
    border-radius: 14px;
    padding: 24px;
    text-align: center;
    margin-bottom: 20px;
}
.upload-title { font-size: 15px; font-weight: 600; color: #003A8F; margin-bottom: 6px; }
.upload-sub   { font-size: 12px; color: #4A4A4A; }

/* Streamlit metric override */
[data-testid="metric-container"] { background: #FFFFFF; border-radius: 12px; padding: 14px; box-shadow: 0 2px 8px rgba(0,58,143,0.10); border-left: 3px solid #003A8F; }
[data-testid="metric-container"] label { color: #4A4A4A !important; }
[data-testid="metric-container"] [data-testid="stMetricValue"] { color: #003A8F !important; font-weight: 700; }

/* Streamlit tabs */
[data-testid="stTabs"] [data-baseweb="tab"] { color: #4A4A4A; }
[data-testid="stTabs"] [aria-selected="true"] { color: #003A8F !important; border-bottom-color: #003A8F !important; }

/* Streamlit buttons */
[data-testid="stButton"] button {
    background: #003A8F;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
}
[data-testid="stButton"] button:hover {
    background: #4A90E2;
    color: #FFFFFF;
}

/* Download button */
[data-testid="stDownloadButton"] {
    margin-top: -12px !important;
}
[data-testid="stDownloadButton"] button {
    background: #003A8F;
    color: #FFFFFF;
    border: none;
    border-radius: 6px;
    padding: 4px 12px !important;
    font-size: 12px !important;
    height: auto !important;
    min-height: unset !important;
    line-height: 1.4 !important;
}
[data-testid="stDownloadButton"] button:hover {
    background: #4A90E2;
}

/* Page background */
.stApp { background: #F5F7FA; }

/* Hide default Streamlit header */
header[data-testid="stHeader"] { background: transparent; }

/* ── Multiselect tags (L1 × L2 × L3) ── */
[data-baseweb="tag"] {
    background-color: #003A8F !important;
    border: none !important;
}
[data-baseweb="tag"] span { color: #FFFFFF !important; }
[data-baseweb="tag"] [role="presentation"] { color: #FFFFFF !important; }

/* ── Radio buttons ── */
[data-baseweb="radio"] [aria-checked="true"] div {
    border-color: #003A8F !important;
    background-color: #003A8F !important;
}

/* ── ALL alert/error/warning/info/success boxes ── */
div[role="alert"] {
    background-color: #EBF4FF !important;
    border-color: #003A8F !important;
    color: #4A4A4A !important;
}
div[role="alert"] svg { color: #003A8F !important; fill: #003A8F !important; }
div[role="alert"] p, div[role="alert"] span { color: #4A4A4A !important; }

/* ── Expander ── */
[data-testid="stExpander"] details summary {
    color: #003A8F !important;
}

/* ── Progress/ProgressColumn bar ── */
[data-testid="stProgressBarValue"],
div[data-testid="stDataFrame"] div[role="progressbar"] > div {
    background-color: #003A8F !important;
}

/* ── Links ── */
a { color: #003A8F !important; }
a:hover { color: #4A90E2 !important; }

/* ── Checkbox ── */
[data-baseweb="checkbox"] [aria-checked="true"] div {
    background-color: #003A8F !important;
    border-color: #003A8F !important;
}
</style>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style="padding: 8px 0 16px;">
      <div style="margin-bottom:4px;">
        <div style="font-size:16px;font-weight:600;color:white !important;">Leoni</div>
        <div style="font-size:11px;color:rgba(255,255,255,0.4) !important;">Production Dashboard</div>
      </div>
    </div>
    <hr style="border-color:rgba(255,255,255,0.07);margin:0 0 16px;">
    """, unsafe_allow_html=True)

    st.markdown('<div style="font-size:10px;color:rgba(255,255,255,0.3);text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;">Navigation</div>', unsafe_allow_html=True)

    if "nav_page" not in st.session_state:
        st.session_state["nav_page"] = "Vue d'ensemble"

    nav_pages = ["Vue d'ensemble", "Données détaillées", "Références faisceaux"]
    nav_sel = st.radio("", nav_pages,
                       index=nav_pages.index(st.session_state["nav_page"]),
                       key="nav_radio",
                       label_visibility="collapsed")
    if nav_sel != st.session_state["nav_page"]:
        st.session_state["nav_page"] = nav_sel
        st.rerun()
    page = st.session_state["nav_page"]

    st.markdown('<hr style="border-color:rgba(255,255,255,0.07);margin:20px 0;">', unsafe_allow_html=True)
    st.markdown('<div style="font-size:10px;color:rgba(255,255,255,0.3);text-transform:uppercase;letter-spacing:1px;margin-bottom:10px;">Filtres</div>', unsafe_allow_html=True)

    # LIGNE filter — dynamique selon les données chargées
    st.markdown('<div style="font-size:10px;color:rgba(255,255,255,0.35);text-transform:uppercase;letter-spacing:1px;margin-bottom:4px;">Ligne</div>', unsafe_allow_html=True)
    _raw_preview = st.session_state.get("raw_data", None)
    if _raw_preview is not None:
        import pandas as _pd
        _tmp = _raw_preview.copy()
        _tmp.columns = range(len(_tmp.columns))
        all_lignes = sorted(_tmp.iloc[2:, 0].dropna().astype(str).str.strip().unique().tolist())
        all_lignes = [l for l in all_lignes if re.match(r"^L\d+$", l)]
        cols_ligne = st.columns(len(all_lignes)) if all_lignes else st.columns(1)
        ligne_filter = []
        for i, lig in enumerate(all_lignes):
            if cols_ligne[i].checkbox(lig, value=True, key=f"ligne_cb_{lig}"):
                ligne_filter.append(lig)
    else:
        ligne_filter = []

    # SHIFT filter
    st.markdown('<div style="font-size:10px;color:rgba(255,255,255,0.35);text-transform:uppercase;letter-spacing:1px;margin-top:10px;margin-bottom:4px;">Shift</div>', unsafe_allow_html=True)
    shift_sel = st.radio("", ["Tous", "S1", "S2", "S3"], horizontal=True, label_visibility="collapsed", key="shift_radio")
    shift_filter = {"Tous": "Tous", "S1": "Shift 1", "S2": "Shift 2", "S3": "Shift 3"}[shift_sel]

    st.markdown("""
<style>
/* === SIDEBAR RADIO: hide Streamlit auto-generated widget label === */
section[data-testid="stSidebar"] .stRadio [data-testid="stWidgetLabel"],
section[data-testid="stSidebar"] .stRadio [data-testid="stWidgetLabel"] * {
    font-size:0 !important;
    color:transparent !important;
    height:0 !important;
    min-height:0 !important;
    line-height:0 !important;
    margin:0 !important;
    padding:0 !important;
    border:none !important;
    visibility:hidden !important;
    overflow:hidden !important;
    pointer-events:none !important;
}

/* === Pills container === */
section[data-testid="stSidebar"] .stRadio > div[role="radiogroup"] {
    display:flex !important; gap:5px !important; flex-wrap:wrap !important;
    flex-direction:row !important; align-items:center !important;
}

/* === Individual pill labels === */
section[data-testid="stSidebar"] .stRadio > div[role="radiogroup"] label {
    display:inline-flex !important; align-items:center !important;
    justify-content:center !important; cursor:pointer !important;
    height:28px !important; min-width:46px !important; padding:0 12px !important;
    border-radius:20px !important;
    border:1px solid rgba(255,255,255,0.22) !important;
    background:rgba(255,255,255,0.08) !important;
    color:rgba(255,255,255,0.75) !important;
    font-size:12px !important; font-weight:400 !important;
    white-space:nowrap !important; box-sizing:border-box !important;
}

section[data-testid="stSidebar"] .stRadio > div[role="radiogroup"] label:has(input:checked) {
    background:transparent !important; color:#FFFFFF !important;
    border-color:rgba(255,255,255,0.85) !important; font-weight:700 !important;
}

section[data-testid="stSidebar"] .stRadio input[type="radio"] { display:none !important; }

section[data-testid="stSidebar"] .stRadio > div[role="radiogroup"] label p { color:inherit !important; margin:0 !important; font-size:12px !important; }

/* === NAV RADIO: vertical full-width pills === */
section[data-testid="stSidebar"] .stRadio:has([data-testid="nav_radio"]) > div[role="radiogroup"] {
    flex-direction:column !important; align-items:stretch !important;
}
section[data-testid="stSidebar"] .stRadio:has([data-testid="nav_radio"]) > div[role="radiogroup"] label {
    width:100% !important; border-radius:10px !important;
    min-width:unset !important; justify-content:center !important;
}
</style>""", unsafe_allow_html=True)




# ═══════════════════════════════════════════════════════════════════════════════
# DATA LOADING
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown('<div style="display:flex;align-items:center;gap:12px;margin-bottom:20px;">'
            '<span style="font-size:22px;font-weight:600;color:#003A8F;">Dashboard Production</span>'
            '<span style="background:#EBF4FF;color:#003A8F;font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px;">Leoni</span>'
            '</div>', unsafe_allow_html=True)

# Upload zone compacte
with st.expander("📂 Importer fichiers (DATA + Références)", expanded=False):
    col_up1, col_up2 = st.columns(2)
    with col_up1:
        f_data = st.file_uploader("Fichier Data Production (.xlsx)", type=["xlsx","csv"], key="data_file")
    with col_up2:
        f_ref  = st.file_uploader("Fichier Références Faisceaux (.xlsx)", type=["xlsx","csv"], key="ref_file")

# ── Load Data ─────────────────────────────────────────────────────────────────
# hash_funcs: Streamlit hache l UploadedFile b son contenu (getvalue) — cache valide
@st.cache_data(show_spinner=False, hash_funcs={"streamlit.runtime.uploaded_file_manager.UploadedFile": lambda f: f.getvalue()})
def load_data_file(f):
    """Cached: ne re-parse que si le fichier change."""
    if f is None:
        return None
    else:
        from io import BytesIO
        buf = BytesIO(f.getvalue())
        if f.name.endswith(".xlsx"):
            raw = pd.read_excel(buf, sheet_name=0, header=None)
        else:
            return pd.read_csv(BytesIO(f.getvalue()))

    row0 = raw.iloc[0].fillna("").astype(str).str.strip()
    row1 = raw.iloc[1].fillna("").astype(str).str.strip()
    has_two_header = row1.str.contains("Shift", na=False).any()

    if has_two_header:
        combined = []
        last_day = ""
        for r0, r1 in zip(row0, row1):
            if r0 and r0 != "nan":
                last_day = r0
            if r1 and r1 != "nan":
                combined.append((last_day + "_" + r1) if last_day else r1)
            else:
                combined.append(last_day if last_day else r0)
        df = raw.iloc[2:].copy()
        df.columns = combined
    else:
        df = raw.iloc[1:].copy()
        df.columns = row0.tolist()

    df.columns = [str(c).strip() for c in df.columns]
    df.columns = [c if c != "Référence" else "Reference" for c in df.columns]
    df = df.reset_index(drop=True)
    return df

@st.cache_data(show_spinner=False, hash_funcs={"streamlit.runtime.uploaded_file_manager.UploadedFile": lambda f: f.getvalue()})
def load_ref_file(f):
    """Cached: ne re-parse que si le fichier change."""
    if f is None:
        return None
    from io import BytesIO
    buf = BytesIO(f.getvalue())
    return pd.read_excel(buf, sheet_name=0) if f.name.endswith(".xlsx") else pd.read_csv(BytesIO(f.getvalue()))

_loaded     = load_data_file(f_data)
_loaded_ref = load_ref_file(f_ref)

if _loaded is not None:
    st.session_state["raw_data"] = _loaded
if _loaded_ref is not None:
    st.session_state["df_ref"] = _loaded_ref

raw_data = st.session_state.get("raw_data", None)
df_ref   = st.session_state.get("df_ref", None)

if raw_data is None:
    st.warning("⬆️ Importez votre fichier **Data Production (.xlsx)** ci-dessus pour commencer.")
    st.stop()

# ── Clean & restructure ───────────────────────────────────────────────────────
JOURS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi"]

@st.cache_data(show_spinner=False)
def build_long_df(raw_data):
    """Vectorized melt — 10-50x plus rapide que iterrows."""
    raw = raw_data.copy()
    raw = raw.dropna(subset=["Ligne"])
    raw = raw[raw["Ligne"].astype(str).str.strip().str.match(r'^L\d+$')]
    raw["Ligne"] = raw["Ligne"].astype(str).str.strip()

    cols = list(raw.columns)
    id_vars = ["Ligne", "Projet", "Reference", "Workplace"]
    id_vars = [c for c in id_vars if c in cols]

    # Détecter colonnes jour/shift disponibles
    val_cols = []
    for jour in JOURS:
        for shift, label in [("_Shift 1", "Shift 1"), ("_Shift 2", "Shift 2"), ("_Shift 3", "Shift 3")]:
            col = jour + shift
            if col in cols:
                val_cols.append((col, jour, label))
        if jour in cols and (jour + "_Shift 1") not in cols:
            val_cols.append((jour, jour, "Shift 1"))
            idx = cols.index(jour)
            if idx + 1 < len(cols):
                val_cols.append((cols[idx + 1], jour, "Shift 2"))
            if idx + 2 < len(cols):
                val_cols.append((cols[idx + 2], jour, "Shift 3"))

    if not val_cols:
        # Fallback : colonne Production directe
        prod_col = next((c for c in cols if c.lower() == "production"), None)
        if prod_col:
            out = raw[id_vars + [prod_col]].copy()
            out = out.rename(columns={
                "Ligne": "ligne", "Projet": "projet",
                "Reference": "reference", "Workplace": "workplace",
                prod_col: "production"
            })
            out["jour"] = "—"; out["shift"] = "—"
            out["production"] = pd.to_numeric(out["production"], errors="coerce").fillna(0)
            return out[out["production"] > 0].reset_index(drop=True)
        return pd.DataFrame(columns=["ligne","projet","reference","workplace","jour","shift","production"])

    frames = []
    for col, jour, shift_label in val_cols:
        if col not in cols:
            continue
        tmp = raw[id_vars + [col]].copy()
        tmp.columns = [*id_vars, "production"]
        tmp["jour"]  = jour
        tmp["shift"] = shift_label
        frames.append(tmp)

    if not frames:
        return pd.DataFrame(columns=["ligne","projet","reference","workplace","jour","shift","production"])

    df_long = pd.concat(frames, ignore_index=True)
    df_long = df_long.rename(columns={
        "Ligne": "ligne", "Projet": "projet",
        "Reference": "reference", "Workplace": "workplace"
    })
    df_long["production"] = pd.to_numeric(df_long["production"], errors="coerce")
    df_long = df_long[df_long["production"] > 0].reset_index(drop=True)
    for c in ["ligne","projet","reference","workplace"]:
        if c in df_long.columns:
            df_long[c] = df_long[c].astype(str).str.strip()
    return df_long

df = build_long_df(raw_data)

# ── Apply filters ─────────────────────────────────────────────────────────────
df = df[df["ligne"].isin(ligne_filter)] if ligne_filter else df.iloc[0:0]
if shift_filter != "Tous":
    df = df[df["shift"] == shift_filter]

if df.empty:
    if ligne_filter:
        st.warning("⚠️ Aucune donnée après filtres.")
    else:
        pass  # continue to show 0

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE : VUE D'ENSEMBLE
# ═══════════════════════════════════════════════════════════════════════════════
# ── Palette couleurs lignes — bien distinctes visuellement ───────────────────
# ── Palette Leoni Blue — illimitée, toujours homogène ────────────────────────
# 20 tons distincts dans la famille bleu Leoni — couvre L1 à L20+
LEONI_PALETTE = [
    "#003A8F",  # L1  — Leoni Blue primaire
    "#4A90E2",  # L2  — Bleu accent
    "#1A5CB0",  # L3  — Bleu moyen foncé
    "#6DAEE8",  # L4  — Bleu pastel
    "#002266",  # L5  — Bleu marine profond
    "#3478C5",  # L6  — Bleu roi
    "#0A4FA0",  # L7  — Bleu standard
    "#89C4F4",  # L8  — Bleu très clair
    "#001A4D",  # L9  — Bleu nuit
    "#5BA3D9",  # L10 — Bleu ciel
    "#2562B0",  # L11 — Bleu intermédiaire
    "#7BBCE0",  # L12 — Bleu glacé
    "#012E72",  # L13 — Bleu sombre
    "#3D8EE8",  # L14 — Bleu vif
    "#0E3F8A",  # L15 — Bleu profond
    "#A8D4F5",  # L16 — Bleu très pâle
    "#1C4E96",  # L17 — Bleu moyen
    "#63B3ED",  # L18 — Bleu doux
    "#00256B",  # L19 — Bleu foncé
    "#2176C7",  # L20 — Bleu électrique
]

# Mapping automatique : L1→index 0, L2→index 1, Ln→index n-1
def get_line_color(ligne_id):
    idx = int("".join(filter(str.isdigit, ligne_id)) or 1) - 1
    return LEONI_PALETTE[idx % len(LEONI_PALETTE)]

COLORS = {f"L{i+1}": LEONI_PALETTE[i % len(LEONI_PALETTE)] for i in range(20)}
ACCENT = {k: "#EBF4FF" for k in COLORS}

if page == "Vue d'ensemble":

    # ── KPI Cards ───────────────────────────────────────────────────────────────
    total_prod = df["production"].sum() if not df.empty else 0

    c1, = st.columns(1)
    with c1:
        st.metric("🏭 Total Production", f"{int(total_prod):,}")

    if not df.empty:
        st.markdown("---")

    if not df.empty:
        # ── Graphique 1 — Production par ligne ──────────────────────────────────
        st.markdown('<div class="section-header"><span class="section-dot"></span>Production par ligne</div>', unsafe_allow_html=True)
        by_ligne = df.groupby("ligne")["production"].sum().reset_index().sort_values("ligne")
        y_max = by_ligne["production"].max()

        fig_bar = go.Figure(go.Bar(
            x=by_ligne["ligne"],
            y=by_ligne["production"],
            marker_color=[get_line_color(l) for l in by_ligne["ligne"]],
            marker_line_width=0,
            text=by_ligne["production"].apply(lambda x: f"{int(x):,}"),
            textposition="inside",
            textfont=dict(color="white", size=13, family="Inter"),
            insidetextanchor="middle",
            hovertemplate="<b>%{x}</b> : %{y:,}<extra></extra>",
        ))
        fig_bar.update_layout(
            plot_bgcolor="white", paper_bgcolor="white",
            margin=dict(t=15, b=10, l=0, r=0), height=290,
            showlegend=False,
            xaxis=dict(showgrid=False, tickfont=dict(size=13, color="#4A4A4A")),
            yaxis=dict(showgrid=True, gridcolor="#f0f4fb", tickfont=dict(size=11, color="#4A4A4A"),
                       range=[0, y_max * 1.08]),
            bargap=0.35,
        )
        st.plotly_chart(fig_bar, use_container_width=True)

        # ── Graphique 2 — Trend par jour ────────────────────────────────────────
        st.markdown('<div class="section-header"><span class="section-dot"></span>Trend de production par jour</div>', unsafe_allow_html=True)

        if "jour" in df.columns and df["jour"].nunique() > 1:
            trend_df = df.groupby(["jour","ligne"])["production"].sum().reset_index()
            order_map = {j: i for i, j in enumerate(JOURS)}
            fig_trend = go.Figure()
            sorted_lignes = sorted(df["ligne"].unique())
            days_present = [j for j in JOURS if j in trend_df["jour"].values]
            for ligne_id in sorted_lignes:
                sub = trend_df[trend_df["ligne"] == ligne_id].copy()
                sub = sub.sort_values("jour", key=lambda s: s.map(lambda x: order_map.get(x, 99)))
                color = get_line_color(ligne_id)
                fig_trend.add_trace(go.Scatter(
                    x=sub["jour"], y=sub["production"],
                    mode="lines+markers+text",
                    name=ligne_id,
                    line=dict(color=color, width=2.5),
                    marker=dict(size=9, color=color, line=dict(color="white", width=1.5)),
                    text=sub["production"].apply(lambda x: f"{int(x):,}"),
                    textposition="top center",
                    textfont=dict(size=10, color=color),
                    hovertemplate=f"<b>{ligne_id}</b> — %{{x}} : <b>%{{y:,}}</b><extra></extra>",
                    cliponaxis=False,
                ))
            trend_ymax = trend_df["production"].max()
            fig_trend.update_layout(
                plot_bgcolor="white", paper_bgcolor="white",
                margin=dict(t=30, b=10, l=40, r=20), height=400,
                xaxis=dict(
                    categoryorder="array",
                    categoryarray=days_present,
                    showgrid=True, gridcolor="#f0f4fb",
                    tickfont=dict(size=13, color="#4A4A4A"),
                    linecolor="#e8eef8", linewidth=1,
                ),
                yaxis=dict(
                    showgrid=True, gridcolor="#f0f4fb",
                    tickfont=dict(size=11, color="#4A4A4A"),
                    zeroline=True, zerolinecolor="#e8eef8",
                    range=[0, trend_ymax * 1.18],
                ),
                # Légende à droite pour ne pas écraser le graphe
                legend=dict(
                    orientation="v", yanchor="middle", y=0.5,
                    xanchor="left", x=1.01,
                    font=dict(size=12), bgcolor="rgba(255,255,255,0.8)",
                    bordercolor="#e8eef8", borderwidth=1,
                ),
                hovermode="x unified",
            )
            st.plotly_chart(fig_trend, use_container_width=True)
        else:
            # Fallback : barres horizontales
            by_l = df.groupby("ligne")["production"].sum().reset_index()
            fig_h = go.Figure(go.Bar(
                x=by_l["production"], y=by_l["ligne"], orientation="h",
                marker_color=[get_line_color(l) for l in by_l["ligne"]],
                text=by_l["production"].apply(lambda x: f"{int(x):,}"),
                textposition="inside",
                textfont=dict(color="white", size=12),
                insidetextanchor="middle",
            ))
            fig_h.update_layout(plot_bgcolor="white", paper_bgcolor="white",
                                 margin=dict(t=10,b=10,l=0,r=0), height=220, showlegend=False)
            st.plotly_chart(fig_h, use_container_width=True)

        # ── Graphique 3 — Production par Projet ─────────────────────────────────
        st.markdown("---")
        st.markdown('<div class="section-header"><span class="section-dot"></span>Production par Projet</div>', unsafe_allow_html=True)

        proj_df = df.groupby("projet").agg(
            production=("production", "sum"),
        ).reset_index()
        proj_df = proj_df[proj_df["projet"].str.strip() != ""].copy()
        proj_df = proj_df.sort_values("production", ascending=False).reset_index(drop=True)

        if not proj_df.empty:
            # Dégradé de bleus distincts — pas de répétition consécutive
            proj_palette = LEONI_PALETTE
            n = len(proj_df)
            proj_colors = (proj_palette * ((n // len(proj_palette)) + 1))[:n]

            proj_ymax = proj_df["production"].max()
            fig_proj_prod = go.Figure(go.Bar(
                x=proj_df["projet"],
                y=proj_df["production"],
                marker_color=proj_colors,
                marker_line_width=0,
                text=proj_df["production"].apply(lambda x: f"{int(x):,}"),
                textposition="inside",
                textfont=dict(color="white", size=12, family="Inter"),
                insidetextanchor="middle",
                hovertemplate="<b>%{x}</b><br>Production : %{y:,}<extra></extra>",
            ))
            fig_proj_prod.update_layout(
                plot_bgcolor="white", paper_bgcolor="white",
                margin=dict(t=15, b=60, l=0, r=0), height=370,
                xaxis=dict(showgrid=False, tickfont=dict(size=11, color="#4A4A4A"), tickangle=-35),
                yaxis=dict(showgrid=True, gridcolor="#f0f4fb",
                           tickfont=dict(size=11, color="#4A4A4A"),
                           title="Unités produites", title_font=dict(color="#003A8F"),
                           range=[0, proj_ymax * 1.08]),
                showlegend=False,
                bargap=0.3,
            )
            st.plotly_chart(fig_proj_prod, use_container_width=True)

            st.markdown('<div class="section-header" style="margin-top:10px;"><span class="section-dot"></span>Tableau récapitulatif par projet</div>', unsafe_allow_html=True)
            recap = proj_df.copy()
            recap["Production"] = recap["production"].apply(lambda x: f"{int(x):,}")
            recap = recap.rename(columns={"projet": "Projet"})[["Projet", "Production"]]
            st.dataframe(recap, use_container_width=True, hide_index=True)
        else:
            st.info("ℹ️ Aucune donnée projet disponible après filtres.")


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE : DONNÉES DÉTAILLÉES
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "Données détaillées":
    st.markdown('<div class="section-header"><span class="section-dot"></span>Table de production complète</div>', unsafe_allow_html=True)

    display = df.copy()
    display = display.rename(columns={
        "ligne": "Ligne", "projet": "Projet", "reference": "Référence",
        "workplace": "Workplace", "jour": "Jour", "shift": "Shift",
        "production": "Production",
    })

    # Filtres rapides
    cf1, cf2, cf3 = st.columns(3)
    with cf1:
        search = st.text_input("🔍 Rechercher", placeholder="Ligne, projet, référence...")
    with cf2:
        sort_col = st.selectbox("Trier par", ["Production", "Ligne"])
    with cf3:
        sort_asc = st.radio("Ordre", ["Décroissant", "Croissant"], horizontal=True) == "Croissant"

    if search:
        mask = display.apply(lambda r: search.lower() in str(r).lower(), axis=1)
        display = display[mask]

    display = display.sort_values(sort_col, ascending=sort_asc).reset_index(drop=True)

    st.dataframe(
        display,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Production": st.column_config.ProgressColumn("Production", max_value=int(display["Production"].max()) if not display.empty else 1, format="%d"),
        }
    )

    st.markdown(f"**{len(display)}** ligne(s) affichée(s)")

    # Export
    csv = display.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Exporter CSV", csv, "production_export.csv", "text/csv")


# ═══════════════════════════════════════════════════════════════════════════════
# PAGE : RÉFÉRENCES FAISCEAUX
# ═══════════════════════════════════════════════════════════════════════════════
elif page == "Références faisceaux":
    st.markdown('<div class="section-header"><span class="section-dot"></span>Catalogue des références faisceaux</div>', unsafe_allow_html=True)

    if df_ref is not None:
        # Stats
        r1, r2, r3 = st.columns(3)
        r1.metric("📦 Total références", len(df_ref))
        r2.metric("🏷️ Steps", df_ref["step"].nunique() if "step" in df_ref.columns else "—")
        r3.metric("🏗️ Projets", df_ref["Projet"].nunique() if "Projet" in df_ref.columns else "—")

        st.markdown("---")
        st.dataframe(df_ref, use_container_width=True, hide_index=True)

    else:
        st.warning("⏳ Importez un fichier Références Faisceaux pour afficher cette section.")

    # ── Workplace lookup section ──────────────────────────────────────────────
    st.markdown("---")
    st.markdown('<div class="section-header"><span class="section-dot"></span>Workplaces DATA → Correspondance Référence faisceaux</div>', unsafe_allow_html=True)

    if df_ref is not None and not df.empty and "reference" in df.columns and "workplace" in df.columns:
        # Build lookup: reference → workplace from ref file
        ref_wp_col = next((c for c in df_ref.columns if c.lower() == "workplace"), None)
        ref_ref_col = next((c for c in df_ref.columns if c.lower() == "reference"), None)

        # Get unique (workplace_data, reference) pairs from DATA
        wp_data = (
            df[["workplace", "reference"]]
            .drop_duplicates()
            .dropna(subset=["reference"])
            .query("reference != '' and workplace != ''")
            .copy()
        )

        if ref_wp_col and ref_ref_col:
            # Merge with ref file to get the ref-file workplace
            ref_lookup = df_ref[[ref_ref_col, ref_wp_col]].rename(
                columns={ref_ref_col: "reference", ref_wp_col: "Workplace (Référence faisceaux)"}
            )
            wp_merged = wp_data.merge(ref_lookup, on="reference", how="left")
            wp_merged = wp_merged.rename(columns={
                "workplace":  "Workplace (DATA)",
                "reference":  "Référence",
            })
            # Flag mismatches
            wp_merged["Statut"] = wp_merged.apply(
                lambda r: "✅ Identique" if pd.notna(r["Workplace (Référence faisceaux)"]) and
                          str(r["Workplace (DATA)"]).strip() == str(r["Workplace (Référence faisceaux)"]).strip()
                          else ("⚠️ Différent" if pd.notna(r["Workplace (Référence faisceaux)"]) else "❓ Non trouvé"),
                axis=1
            )
            st.dataframe(wp_merged[["Référence", "Workplace (DATA)", "Workplace (Référence faisceaux)", "Statut"]],
                         use_container_width=True, hide_index=True)

            n_diff    = (wp_merged["Statut"] == "⚠️ Différent").sum()
            n_missing = (wp_merged["Statut"] == "❓ Non trouvé").sum()
            n_ok      = (wp_merged["Statut"] == "✅ Identique").sum()
            wc1, wc2, wc3 = st.columns(3)
            wc1.metric("✅ Identiques",  n_ok)
            wc2.metric("⚠️ Différents",  n_diff)
            wc3.metric("❓ Non trouvés", n_missing)
        else:
            # Just show DATA workplaces with their reference
            wp_data = wp_data.rename(columns={"workplace": "Workplace (DATA)", "reference": "Référence"})
            st.dataframe(wp_data, use_container_width=True, hide_index=True)
            st.info("ℹ️ Colonne 'Workplace' non trouvée dans le fichier Référence — affichage DATA uniquement.")
    else:
        st.info("ℹ️ Chargez les deux fichiers pour voir la correspondance des Workplaces.")

    # ── Reference Comparison Feature ─────────────────────────────────────────
    st.markdown("---")
    if st.button("🔍 Comparer références DATA ↔ Fichier Référence"):
        if df_ref is None or not any(c.lower() == "reference" for c in df_ref.columns):
            st.warning("⚠️ Fichier Références Faisceaux non chargé ou colonne 'Reference' introuvable.")
        elif df.empty or "reference" not in df.columns:
            st.warning("⚠️ Données de production vides ou colonne 'reference' introuvable.")
        else:
            import html as html_lib
            _ref_col = next(c for c in df_ref.columns if c.lower() == "reference")

            # Clean both sets
            data_refs = set(df["reference"].dropna().astype(str).str.strip().loc[lambda s: s != ""])
            ref_refs  = set(df_ref[_ref_col].dropna().astype(str).str.strip().loc[lambda s: s != ""])

            # Références dans DATA mais pas dans le fichier Référence
            only_in_data = sorted(data_refs - ref_refs)
            # Références dans le fichier Référence mais pas dans DATA
            only_in_ref  = sorted(ref_refs  - data_refs)
            # Références communes aux deux fichiers
            common_refs  = sorted(data_refs & ref_refs)

            def li_items(items):
                return "".join(f"      <li>{html_lib.escape(i)}</li>\n" for i in items) or "      <li><em>Aucun</em></li>\n"

            # ── Build workplace table rows for HTML report ─────────────────────
            ref_wp_col_html = next((c for c in df_ref.columns if c.lower() == "workplace"), None)
            wp_table_rows = ""
            ref_wp_map = {}
            if not df.empty and "reference" in df.columns and "workplace" in df.columns and ref_wp_col_html:
                wp_pairs = (
                    df[["workplace", "reference"]]
                    .drop_duplicates()
                    .dropna(subset=["reference"])
                    .query("reference != '' and workplace != ''")
                )
                _ref_col_html = next((c for c in df_ref.columns if c.lower() == "reference"), "Reference")
                ref_wp_map = dict(zip(
                    df_ref[_ref_col_html].astype(str).str.strip(),
                    df_ref[ref_wp_col_html].astype(str).str.strip()
                ))
                for _, row_wp in wp_pairs.iterrows():
                    ref_val     = html_lib.escape(str(row_wp["reference"]).strip())
                    wp_data_val = html_lib.escape(str(row_wp["workplace"]).strip())
                    wp_ref_val  = html_lib.escape(ref_wp_map.get(str(row_wp["reference"]).strip(), "—"))
                    if wp_ref_val == "—":
                        status_html = '<span style="background:#EBF4FF;color:#4A4A4A;padding:2px 8px;border-radius:12px;font-size:11px;font-weight:600;">❓ Non trouvé</span>'
                    elif wp_data_val == wp_ref_val:
                        status_html = '<span style="background:#EBF4FF;color:#003A8F;padding:2px 8px;border-radius:12px;font-size:11px;font-weight:600;">✅ Identique</span>'
                    else:
                        status_html = '<span style="background:#F5F7FA;color:#4A4A4A;padding:2px 8px;border-radius:12px;font-size:11px;font-weight:600;">⚠️ Différent</span>'
                    wp_table_rows += f"""        <tr>
          <td style="font-family:monospace;font-size:12px;color:#003A8F;">{ref_val}</td>
          <td>{wp_data_val}</td>
          <td>{wp_ref_val}</td>
          <td>{status_html}</td>
        </tr>\n"""

            workplace_section = ""
            if wp_table_rows:
                workplace_section = f"""
  <div class="card card-blue">
    <div class="card-header">
      <span class="icon">🏗️</span>
      <span class="card-title">Correspondance Workplaces — DATA vs Référence faisceaux</span>
    </div>
    <table style="width:100%;border-collapse:collapse;font-size:13px;">
      <thead>
        <tr>
          <th style="padding:10px 14px;text-align:left;font-size:11px;color:#FFFFFF;background:#003A8F;text-transform:uppercase;letter-spacing:0.5px;border-bottom:2px solid #4A90E2;">Référence</th>
          <th style="padding:10px 14px;text-align:left;font-size:11px;color:#FFFFFF;background:#003A8F;text-transform:uppercase;letter-spacing:0.5px;border-bottom:2px solid #4A90E2;">Workplace (DATA)</th>
          <th style="padding:10px 14px;text-align:left;font-size:11px;color:#FFFFFF;background:#003A8F;text-transform:uppercase;letter-spacing:0.5px;border-bottom:2px solid #4A90E2;">Workplace (Référence)</th>
          <th style="padding:10px 14px;text-align:left;font-size:11px;color:#FFFFFF;background:#003A8F;text-transform:uppercase;letter-spacing:0.5px;border-bottom:2px solid #4A90E2;">Statut</th>
        </tr>
      </thead>
      <tbody>
{wp_table_rows}      </tbody>
    </table>
  </div>
"""

            # ── Affichage inline dans Streamlit ───────────────────────────────
            st.markdown(f"""
            <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-bottom:20px;">
              <div style="background:#FFFFFF;border-radius:12px;border-left:4px solid #003A8F;border:1px solid #e8eef8;border-left:4px solid #003A8F;padding:16px 18px;box-shadow:0 2px 8px rgba(0,58,143,0.08);">
                <div style="font-size:11px;font-weight:600;color:#4A4A4A;text-transform:uppercase;margin-bottom:6px;">✅ Communes</div>
                <div style="font-size:28px;font-weight:700;color:#003A8F;">{len(common_refs)}</div>
                <div style="font-size:12px;color:#4A4A4A;margin-top:4px;">présentes dans les deux fichiers</div>
              </div>
              <div style="background:#FFFFFF;border-radius:12px;border-left:4px solid #4A4A4A;border:1px solid #e8eef8;border-left:4px solid #4A4A4A;padding:16px 18px;box-shadow:0 2px 8px rgba(0,58,143,0.08);">
                <div style="font-size:11px;font-weight:600;color:#4A4A4A;text-transform:uppercase;margin-bottom:6px;">❌ DATA uniquement</div>
                <div style="font-size:28px;font-weight:700;color:#4A4A4A;">{len(only_in_data)}</div>
                <div style="font-size:12px;color:#4A4A4A;margin-top:4px;">absentes du fichier Référence</div>
              </div>
              <div style="background:#FFFFFF;border-radius:12px;border-left:4px solid #4A90E2;border:1px solid #e8eef8;border-left:4px solid #4A90E2;padding:16px 18px;box-shadow:0 2px 8px rgba(0,58,143,0.08);">
                <div style="font-size:11px;font-weight:600;color:#4A4A4A;text-transform:uppercase;margin-bottom:6px;">⚠️ Référence uniquement</div>
                <div style="font-size:28px;font-weight:700;color:#4A90E2;">{len(only_in_ref)}</div>
                <div style="font-size:12px;color:#4A4A4A;margin-top:4px;">non utilisées dans DATA</div>
              </div>
            </div>
            """, unsafe_allow_html=True)

            tab1, tab2, tab3 = st.tabs([
                f"❌ DATA sans correspondance ({len(only_in_data)})",
                f"⚠️ Référence non utilisées ({len(only_in_ref)})",
                f"✅ Communes ({len(common_refs)})",
            ])
            with tab1:
                if only_in_data:
                    st.dataframe(pd.DataFrame({"Référence (DATA uniquement)": only_in_data}),
                                 use_container_width=True, hide_index=True)
                else:
                    st.success("Toutes les références DATA ont une correspondance dans le fichier Référence ✅")
            with tab2:
                if only_in_ref:
                    st.dataframe(pd.DataFrame({"Référence (Fichier Réf. uniquement)": only_in_ref}),
                                 use_container_width=True, hide_index=True)
                else:
                    st.success("Toutes les références du fichier Référence sont utilisées dans DATA ✅")
            with tab3:
                if common_refs:
                    st.dataframe(pd.DataFrame({"Référence (commune)": common_refs}),
                                 use_container_width=True, hide_index=True)
                else:
                    st.warning("Aucune référence commune trouvée.")

            # ── Core report HTML : WORKPLACES (pas références) ────────────────
            # Construire liste workplaces pour les références communes
            common_wp_rows = ""
            for r in common_refs:
                wp_data_r  = df[df["reference"] == r]["workplace"].iloc[0] if not df[df["reference"] == r].empty else "—"
                wp_ref_r   = ref_wp_map.get(r, "—")
                if wp_ref_r == "—":
                    statut = '<span style="background:#EBF4FF;color:#4A4A4A;padding:2px 8px;border-radius:12px;font-size:11px;">❓ Non trouvé</span>'
                elif str(wp_data_r).strip() == str(wp_ref_r).strip():
                    statut = '<span style="background:#EBF4FF;color:#003A8F;padding:2px 8px;border-radius:12px;font-size:11px;">✅ Identique</span>'
                else:
                    statut = '<span style="background:#F5F7FA;color:#4A4A4A;padding:2px 8px;border-radius:12px;font-size:11px;">⚠️ Différent</span>'
                common_wp_rows += f"""      <tr>
        <td style="font-family:monospace;font-size:12px;color:#003A8F;">{html_lib.escape(r)}</td>
        <td style="font-weight:500;">{html_lib.escape(str(wp_data_r))}</td>
        <td style="font-weight:500;">{html_lib.escape(str(wp_ref_r))}</td>
        <td>{statut}</td>
      </tr>\n"""

            report_body = f"""\
  <div class="card card-blue">
    <div class="card-header">
      <span class="icon">✅</span>
      <span class="card-title">Workplaces — Références communes aux deux fichiers</span>
      <span class="badge badge-blue">{len(common_refs)} référence(s)</span>
    </div>
    <table style="width:100%;border-collapse:collapse;font-size:13px;">
      <thead>
        <tr>
          <th style="padding:10px 14px;text-align:left;font-size:11px;color:#FFFFFF;background:#003A8F;text-transform:uppercase;letter-spacing:0.5px;border-bottom:2px solid #4A90E2;">Référence</th>
          <th style="padding:10px 14px;text-align:left;font-size:11px;color:#FFFFFF;background:#003A8F;text-transform:uppercase;letter-spacing:0.5px;border-bottom:2px solid #4A90E2;">Workplace (DATA)</th>
          <th style="padding:10px 14px;text-align:left;font-size:11px;color:#FFFFFF;background:#003A8F;text-transform:uppercase;letter-spacing:0.5px;border-bottom:2px solid #4A90E2;">Workplace (Référence)</th>
          <th style="padding:10px 14px;text-align:left;font-size:11px;color:#FFFFFF;background:#003A8F;text-transform:uppercase;letter-spacing:0.5px;border-bottom:2px solid #4A90E2;">Statut</th>
        </tr>
      </thead>
      <tbody>
{common_wp_rows}      </tbody>
    </table>
  </div>"""

            # ── Build compact <ul> of workplaces for the <pre><code> section ──
            # ── Build compact <ul> of workplaces for the <pre><code> section ──
            # Workplaces des références communes uniquement (sans doublons)
            data_refs_set = set(df["reference"].dropna().unique())
            ref_refs_set  = set(df_ref["Reference"].dropna().unique()) if "Reference" in df_ref.columns else set()
            common_refs_wp = data_refs_set & ref_refs_set
            # Workplaces dans DATA pour ces références communes
            data_wp_common = set(df[df["reference"].isin(common_refs_wp)]["workplace"].dropna().unique())
            # Workplaces dans REF pour ces références communes
            ref_wp_common  = set(df_ref[df_ref["Reference"].isin(common_refs_wp)]["Workplace"].dropna().unique()) if "Workplace" in df_ref.columns else set()
            seen_wp = sorted(data_wp_common & ref_wp_common)

            wp_li_items = "".join(f"      <li>{html_lib.escape(w)}</li>\n" for w in seen_wp) or "      <li><em>Aucun</em></li>\n"

            compact_body = f"""  <div class="card card-blue">
    <div class="card-header">
      <span class="icon">✅</span>
      <span class="card-title">Workplaces communs aux deux fichiers</span>
      <span class="badge badge-blue">{len(seen_wp)} élément(s)</span>
    </div>
    <ul>
{wp_li_items}    </ul>
  </div>"""

            # ── Escape the COMPACT body for display in <pre><code> ─────────────
            escaped_body = html_lib.escape(compact_body)

            # ── Full HTML report — code HTML only ────────────────────────────
            html_report = f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
  <title>Rapport Écarts Workplaces — Leoni</title>
  <style>
    body {{ font-family: Arial, sans-serif; background: #F5F7FA; margin: 0; padding: 32px; color: #4A4A4A; }}
    .code-section {{ background: white; border-radius: 12px; border: 1px solid #e8eef8; padding: 22px 26px; }}
    .code-section h2 {{ font-size: 15px; font-weight: 600; margin: 0 0 14px; color: #003A8F; }}
    pre {{ background: #F5F7FA; border: 1px solid #e8eef8; border-radius: 8px; padding: 16px; overflow-x: auto; font-size: 12px; line-height: 1.6; white-space: pre-wrap; word-break: break-word; }}
    code {{ font-family: 'Courier New', monospace; color: #4A4A4A; }}
    .copy-btn {{ margin-top: 10px; background: #EBF4FF; color: #003A8F; font-size: 12px; font-weight: 600; padding: 6px 16px; border-radius: 6px; border: 1px solid #4A90E2; cursor: pointer; }}
    .copy-btn:hover {{ background: #003A8F; color: white; }}
  </style>
</head>
<body>
  <div class="code-section">
    <h2>🧾 Code HTML de ce rapport</h2>
    <button class="copy-btn" onclick="navigator.clipboard.writeText(document.getElementById('src').innerText).then(()=>this.innerText='✅ Copié !').catch(()=>this.innerText='❌ Erreur')">📋 Copier le code</button>
    <pre><code id="src">{escaped_body}</code></pre>
  </div>
</body>
</html>"""

            st.download_button(
                label="⬇️ Télécharger le rapport HTML",
                data=html_report.encode("utf-8"),
                file_name="rapport_ecarts_workplaces.html",
                mime="text/html",
            )
