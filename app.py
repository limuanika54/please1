import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import math

st.set_page_config(
    page_title="Eco Vision: Bangladesh",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Dark theme override ──────────────────────────────────────────────────────
st.markdown("""
<style>
/* Global dark background */
.stApp { background-color: #0a0a0a; color: #ffffff; }
section[data-testid="stSidebar"] { background-color: #0d0d0d; border-right: 1px solid #2a2a2a; }
section[data-testid="stSidebar"] * { color: #ffffff !important; }

/* Main area text */
.stMarkdown, .stMarkdown p, .stMarkdown h1, .stMarkdown h2,
.stMarkdown h3, label, .stSelectbox label, div[data-testid="stMetricLabel"],
div[data-testid="stMetricValue"], div[data-testid="stMetricDelta"] {
    color: #ffffff !important;
}

/* Metric cards */
div[data-testid="metric-container"] {
    background: #141414;
    border: 1px solid #2a2a2a;
    border-radius: 8px;
    padding: 12px;
}

/* Selectbox */
div[data-baseweb="select"] > div {
    background-color: #1a1a1a !important;
    border-color: #333 !important;
    color: #ffffff !important;
}

/* Slider */
div[data-testid="stSlider"] div[data-baseweb="slider"] div {
    background: #00c97a !important;
}

/* Headers */
h1, h2, h3 { color: #ffffff !important; }

/* Info/warning/success boxes */
div[data-testid="stAlert"] { border-radius: 6px; }

/* Plotly chart background fix */
.js-plotly-plot { border-radius: 8px; }

/* Tabs */
button[data-baseweb="tab"] { color: #aaaaaa !important; background: #141414 !important; }
button[data-baseweb="tab"][aria-selected="true"] { color: #00c97a !important; border-bottom-color: #00c97a !important; }

/* Remove default streamlit padding/footer */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem; padding-bottom: 1rem; }
</style>
""", unsafe_allow_html=True)

# ── Constants ────────────────────────────────────────────────────────────────
DISTRICTS = [
    {"n": "Dhaka",           "div": "Dhaka",       "km2": 1175,  "lat": 23.81, "lng": 90.41, "t": "urban"},
    {"n": "Faridpur",        "div": "Dhaka",       "km2": 2073,  "lat": 23.61, "lng": 89.84, "t": "cropland"},
    {"n": "Gazipur",         "div": "Dhaka",       "km2": 1800,  "lat": 24.00, "lng": 90.43, "t": "urban"},
    {"n": "Gopalganj",       "div": "Dhaka",       "km2": 1490,  "lat": 23.00, "lng": 89.83, "t": "wetland"},
    {"n": "Kishoreganj",     "div": "Dhaka",       "km2": 2689,  "lat": 24.44, "lng": 90.78, "t": "cropland"},
    {"n": "Madaripur",       "div": "Dhaka",       "km2": 1145,  "lat": 23.16, "lng": 90.20, "t": "wetland"},
    {"n": "Manikganj",       "div": "Dhaka",       "km2": 1379,  "lat": 23.86, "lng": 90.00, "t": "cropland"},
    {"n": "Munshiganj",      "div": "Dhaka",       "km2": 955,   "lat": 23.54, "lng": 90.53, "t": "wetland"},
    {"n": "Narayanganj",     "div": "Dhaka",       "km2": 759,   "lat": 23.62, "lng": 90.50, "t": "urban"},
    {"n": "Narsingdi",       "div": "Dhaka",       "km2": 1141,  "lat": 23.92, "lng": 90.71, "t": "cropland"},
    {"n": "Rajbari",         "div": "Dhaka",       "km2": 1119,  "lat": 23.76, "lng": 89.64, "t": "cropland"},
    {"n": "Shariatpur",      "div": "Dhaka",       "km2": 1181,  "lat": 23.24, "lng": 90.44, "t": "wetland"},
    {"n": "Tangail",         "div": "Dhaka",       "km2": 3414,  "lat": 24.25, "lng": 89.92, "t": "cropland"},
    {"n": "Bandarban",       "div": "Chattogram",  "km2": 4479,  "lat": 22.19, "lng": 92.22, "t": "dense_vegetation"},
    {"n": "Brahmanbaria",    "div": "Chattogram",  "km2": 1927,  "lat": 23.96, "lng": 91.11, "t": "cropland"},
    {"n": "Chandpur",        "div": "Chattogram",  "km2": 1704,  "lat": 23.23, "lng": 90.67, "t": "wetland"},
    {"n": "Chattogram",      "div": "Chattogram",  "km2": 5283,  "lat": 22.36, "lng": 91.78, "t": "vegetation"},
    {"n": "Cumilla",         "div": "Chattogram",  "km2": 3085,  "lat": 23.46, "lng": 91.18, "t": "cropland"},
    {"n": "Cox's Bazar",     "div": "Chattogram",  "km2": 2492,  "lat": 21.43, "lng": 92.01, "t": "dense_vegetation"},
    {"n": "Feni",            "div": "Chattogram",  "km2": 928,   "lat": 23.02, "lng": 91.40, "t": "cropland"},
    {"n": "Khagrachhari",    "div": "Chattogram",  "km2": 2700,  "lat": 23.12, "lng": 91.98, "t": "dense_vegetation"},
    {"n": "Lakshmipur",      "div": "Chattogram",  "km2": 1456,  "lat": 22.94, "lng": 90.84, "t": "cropland"},
    {"n": "Noakhali",        "div": "Chattogram",  "km2": 3601,  "lat": 22.87, "lng": 91.10, "t": "cropland"},
    {"n": "Rangamati",       "div": "Chattogram",  "km2": 6116,  "lat": 22.63, "lng": 92.20, "t": "dense_vegetation"},
    {"n": "Bagerhat",        "div": "Khulna",      "km2": 3959,  "lat": 22.66, "lng": 89.79, "t": "wetland"},
    {"n": "Chuadanga",       "div": "Khulna",      "km2": 1174,  "lat": 23.64, "lng": 88.84, "t": "cropland"},
    {"n": "Jashore",         "div": "Khulna",      "km2": 2606,  "lat": 23.17, "lng": 89.21, "t": "cropland"},
    {"n": "Jhenaidah",       "div": "Khulna",      "km2": 1964,  "lat": 23.54, "lng": 89.17, "t": "cropland"},
    {"n": "Khulna",          "div": "Khulna",      "km2": 4394,  "lat": 22.85, "lng": 89.54, "t": "wetland"},
    {"n": "Kushtia",         "div": "Khulna",      "km2": 1601,  "lat": 23.90, "lng": 89.12, "t": "cropland"},
    {"n": "Magura",          "div": "Khulna",      "km2": 1049,  "lat": 23.49, "lng": 89.42, "t": "cropland"},
    {"n": "Meherpur",        "div": "Khulna",      "km2": 751,   "lat": 23.76, "lng": 88.63, "t": "cropland"},
    {"n": "Narail",          "div": "Khulna",      "km2": 990,   "lat": 23.17, "lng": 89.51, "t": "cropland"},
    {"n": "Satkhira",        "div": "Khulna",      "km2": 3858,  "lat": 22.72, "lng": 89.07, "t": "wetland"},
    {"n": "Bogura",          "div": "Rajshahi",    "km2": 2920,  "lat": 24.85, "lng": 89.37, "t": "cropland"},
    {"n": "Chapai Nawabganj","div": "Rajshahi",    "km2": 1703,  "lat": 24.59, "lng": 88.27, "t": "cropland"},
    {"n": "Joypurhat",       "div": "Rajshahi",    "km2": 965,   "lat": 25.10, "lng": 89.02, "t": "cropland"},
    {"n": "Naogaon",         "div": "Rajshahi",    "km2": 3436,  "lat": 24.80, "lng": 88.94, "t": "cropland"},
    {"n": "Natore",          "div": "Rajshahi",    "km2": 1896,  "lat": 24.42, "lng": 89.00, "t": "cropland"},
    {"n": "Pabna",           "div": "Rajshahi",    "km2": 2371,  "lat": 24.00, "lng": 89.25, "t": "cropland"},
    {"n": "Rajshahi",        "div": "Rajshahi",    "km2": 2407,  "lat": 24.37, "lng": 88.60, "t": "cropland"},
    {"n": "Sirajganj",       "div": "Rajshahi",    "km2": 2498,  "lat": 24.45, "lng": 89.70, "t": "cropland"},
    {"n": "Dinajpur",        "div": "Rangpur",     "km2": 3438,  "lat": 25.63, "lng": 88.64, "t": "cropland"},
    {"n": "Gaibandha",       "div": "Rangpur",     "km2": 2179,  "lat": 25.33, "lng": 89.54, "t": "cropland"},
    {"n": "Kurigram",        "div": "Rangpur",     "km2": 2245,  "lat": 25.81, "lng": 89.64, "t": "wetland"},
    {"n": "Lalmonirhat",     "div": "Rangpur",     "km2": 1247,  "lat": 25.93, "lng": 89.45, "t": "cropland"},
    {"n": "Nilphamari",      "div": "Rangpur",     "km2": 1547,  "lat": 25.93, "lng": 88.86, "t": "cropland"},
    {"n": "Panchagarh",      "div": "Rangpur",     "km2": 1405,  "lat": 26.33, "lng": 88.55, "t": "vegetation"},
    {"n": "Rangpur",         "div": "Rangpur",     "km2": 2308,  "lat": 25.74, "lng": 89.28, "t": "cropland"},
    {"n": "Thakurgaon",      "div": "Rangpur",     "km2": 1781,  "lat": 26.04, "lng": 88.46, "t": "cropland"},
    {"n": "Jamalpur",        "div": "Mymensingh",  "km2": 2032,  "lat": 24.90, "lng": 89.94, "t": "cropland"},
    {"n": "Mymensingh",      "div": "Mymensingh",  "km2": 4363,  "lat": 24.75, "lng": 90.42, "t": "vegetation"},
    {"n": "Netrokona",       "div": "Mymensingh",  "km2": 2744,  "lat": 24.87, "lng": 90.87, "t": "wetland"},
    {"n": "Sherpur",         "div": "Mymensingh",  "km2": 1364,  "lat": 25.02, "lng": 90.02, "t": "vegetation"},
    {"n": "Habiganj",        "div": "Sylhet",      "km2": 2637,  "lat": 24.37, "lng": 91.42, "t": "dense_vegetation"},
    {"n": "Moulvibazar",     "div": "Sylhet",      "km2": 2599,  "lat": 24.48, "lng": 91.78, "t": "dense_vegetation"},
    {"n": "Sunamganj",       "div": "Sylhet",      "km2": 3670,  "lat": 25.07, "lng": 91.39, "t": "wetland"},
    {"n": "Sylhet",          "div": "Sylhet",      "km2": 3490,  "lat": 24.89, "lng": 91.87, "t": "dense_vegetation"},
    {"n": "Barguna",         "div": "Barishal",    "km2": 1831,  "lat": 22.09, "lng": 90.11, "t": "wetland"},
    {"n": "Barishal",        "div": "Barishal",    "km2": 2785,  "lat": 22.70, "lng": 90.36, "t": "wetland"},
    {"n": "Bhola",           "div": "Barishal",    "km2": 3737,  "lat": 22.36, "lng": 90.81, "t": "wetland"},
    {"n": "Jhalokati",       "div": "Barishal",    "km2": 749,   "lat": 22.64, "lng": 90.20, "t": "wetland"},
    {"n": "Patuakhali",      "div": "Barishal",    "km2": 3221,  "lat": 22.36, "lng": 90.33, "t": "wetland"},
    {"n": "Pirojpur",        "div": "Barishal",    "km2": 1308,  "lat": 22.58, "lng": 89.97, "t": "wetland"},
]

EXRATES = {
    2010: 69.65, 2011: 74.15, 2012: 81.86, 2013: 78.10, 2014: 77.64,
    2015: 77.95, 2016: 78.47, 2017: 80.44, 2018: 83.47, 2019: 84.45,
    2020: 84.87, 2021: 85.08, 2022: 91.75, 2023: 106.31, 2024: 115.60,
    2025: 122.48, 2026: 122.77, 2027: 123.07, 2028: 123.36, 2029: 123.66,
    2030: 123.96, 2031: 124.26, 2032: 124.56, 2033: 124.86, 2034: 125.16,
    2035: 125.47,
}

TYPE_COL = {
    "dense_vegetation": "#00c97a",
    "vegetation":       "#7ec94a",
    "cropland":         "#e8a530",
    "urban":            "#888888",
    "wetland":          "#378add",
}
TYPE_LAB = {
    "dense_vegetation": "Dense vegetation",
    "vegetation":       "Vegetation",
    "cropland":         "Cropland",
    "urban":            "Urban",
    "wetland":          "Wetland",
}
ECO_COEF = {"wetland": 14785, "urban": 0, "cropland": 92, "vegetation": 232, "dense_vegetation": 969}

ALL_YEARS = list(range(2010, 2025))
FUTURE_YEARS = list(range(2025, 2036))

PLOTLY_LAYOUT = dict(
    paper_bgcolor="#141414",
    plot_bgcolor="#141414",
    font_color="#cccccc",
    xaxis=dict(gridcolor="#222", tickfont_color="#aaaaaa", title_font_color="#aaaaaa"),
    yaxis=dict(gridcolor="#222", tickfont_color="#aaaaaa", title_font_color="#aaaaaa"),
    legend=dict(font_color="#cccccc", bgcolor="#1a1a1a"),
    margin=dict(l=50, r=20, t=30, b=40),
)

# ── Helper functions ─────────────────────────────────────────────────────────

def gen_ndvi(d: dict) -> list:
    base = {"dense_vegetation": 0.72, "vegetation": 0.60, "cropland": 0.52, "urban": 0.32, "wetland": 0.44}
    b = base[d["t"]]
    result = []
    for i, y in enumerate(ALL_YEARS):
        trend = -0.003 if d["t"] == "urban" else (-0.004 if d["t"] == "dense_vegetation" else 0.001)
        noise = math.sin(i * 2.3 + d["lat"]) * 0.018 + math.cos(i * 1.7 + d["lng"]) * 0.012
        result.append(round(max(0.12, min(0.85, b + trend * (y - 2010) + noise)), 3))
    return result


def calc_par() -> float:
    Gsc, doy, lat, el, ea, kt = 1367, 182, 23.5, 10, 1.5, 1.0
    decl = 23.45 * math.sin(math.radians(360 / 365 * (doy - 81)))
    phi, delta = math.radians(lat), math.radians(decl)
    cosT = math.sin(phi) * math.sin(delta) + math.cos(phi) * math.cos(delta)
    cosT = max(-1, min(1, cosT))
    d2 = 1 / (1 + 0.033 * math.cos(2 * math.pi * doy / 365))
    P = 101.3 * ((293 - 0.0065 * el) / 293) ** 5.26
    W = 0.14 * ea * P + 2.1
    tau = 0.35 + 0.627 * math.exp(-0.00146 * P / (kt * cosT) - 0.075 * (W / cosT) ** 0.4)
    Ks = (Gsc * cosT * tau) / d2
    return 0.45 * Ks * 1e-6 * 365 * 3600 * (4 / 52.3019031)


PAR = calc_par()


def calc_npp(ndvi: float) -> float:
    fpar = max(0.1, min(0.95, -0.168 + 1.24 * ndvi))
    return 1.8 * fpar * (PAR * 0.225)


def carb_rev(npp: float, km2: int, year: int) -> dict:
    tons = (npp / 1000) * 3.67 * km2 * 100
    rate = EXRATES.get(year, 122.48)
    price = 20 * (1.05 ** (year - 2024)) if year >= 2025 else 20.0
    return {"tons": tons, "crore": tons * price * rate / 1e7, "price": price, "rate": rate}


def classify_ndvi(v: float, mean: float, std: float) -> str:
    if v < mean - 2 * std: return "wetland"
    if v < mean - std:     return "urban"
    if v < mean:           return "cropland"
    if v < mean + std:     return "vegetation"
    return "dense_vegetation"


def poly_fit(xs: list, ys: list, targets: list):
    xs, ys = np.array(xs, float), np.array(ys, float)
    targets = np.array(targets, float)
    mx, my = xs.mean(), ys.mean()
    xn = xs - mx
    tn = targets - mx
    Sxx  = (xn**2).sum(); Sxy  = (xn*(ys-my)).sum()
    Sxx2 = (xn**3).sum(); Sx2x2= (xn**4).sum(); Sx2y = (xn**2*(ys-my)).sum()
    det  = Sxx * Sx2x2 - Sxx2**2
    if det:
        b1 = (Sxy * Sx2x2 - Sx2y * Sxx2) / det
        b2 = (Sxx * Sx2y  - Sxx2 * Sxy)  / det
    else:
        b1 = Sxy / Sxx if Sxx else 0
        b2 = 0
    preds = np.clip(my + b1*tn + b2*tn**2, 0.1, 0.85)
    train = my + b1*xn + b2*xn**2
    ss_res = ((ys - train)**2).sum()
    ss_tot = ((ys - my)**2).sum()
    r2 = max(0.0, 1 - ss_res / ss_tot) if ss_tot else 0.0
    return preds.tolist(), round(r2, 3)


# ── Pre-compute NDVI for all districts ───────────────────────────────────────
@st.cache_data
def build_ndvi_cache():
    return {d["n"]: gen_ndvi(d) for d in DISTRICTS}

DIST_NDVI = build_ndvi_cache()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🌿 Eco Vision: Bangladesh")
    st.markdown("---")

    dist_names = [f"{d['n']} ({d['div']})" for d in DISTRICTS]
    sel_label  = st.selectbox("**District**", dist_names, index=0)
    sel_idx    = dist_names.index(sel_label)
    d          = DISTRICTS[sel_idx]

    st.markdown(f"**Area:** {d['km2']:,} km²  \n**Division:** {d['div']}")
    st.markdown("---")

    st.markdown("**Year**")
    year_idx = st.slider("", 0, len(ALL_YEARS) - 1, len(ALL_YEARS) - 1,
                         format="", label_visibility="collapsed")
    sel_year = ALL_YEARS[year_idx]
    st.markdown(f"<h2 style='color:#00c97a;text-align:center;margin:0'>{sel_year}</h2>", unsafe_allow_html=True)

    ndvis = DIST_NDVI[d["n"]]
    mean_ndvi = float(np.mean(ndvis))
    std_ndvi  = float(np.std(ndvis))
    cur_ndvi  = ndvis[year_idx]
    lc_type   = classify_ndvi(cur_ndvi, mean_ndvi, std_ndvi)

    st.markdown(f"**NDVI:** `{cur_ndvi:.3f}`  \n**Land type:** {TYPE_LAB[lc_type]}")
    st.markdown("---")

    z = (cur_ndvi - mean_ndvi) / std_ndvi if std_ndvi else 0
    if z < -2:
        st.error(f"Critical vegetation stress (Z: {z:.2f})")
    elif z < -1:
        st.warning(f"Moderate vegetation stress (Z: {z:.2f})")
    elif z > 2:
        st.warning(f"Unusually high NDVI — flooding risk (Z: {z:.2f})")
    else:
        st.success(f"NDVI within normal range (Z: {z:.2f})")

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(
    "<h1 style='color:#ffffff;margin-bottom:0'>🌿 Eco Vision: Bangladesh</h1>"
    "<p style='color:#aaaaaa;margin-top:4px'>Satellite NDVI · Ecosystem Services · 64 Districts · 2010–2024</p>"
    "<hr style='border-color:#2a2a2a'>",
    unsafe_allow_html=True,
)

# ── Compute metrics ───────────────────────────────────────────────────────────
npp     = calc_npp(cur_ndvi)
cr      = carb_rev(npp, d["km2"], sel_year)
eco_val = ECO_COEF[lc_type] * d["km2"] * 100 / 1e7
total   = cr["crore"] + eco_val
f_ndvi, r2 = poly_fit(ALL_YEARS, ndvis, FUTURE_YEARS)

# ── Metric row ────────────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("NDVI — " + str(sel_year), f"{cur_ndvi:.3f}", f"Z-score: {z:+.2f}")
with c2:
    st.metric("Total economic value", f"{total:.1f} Cr BDT", "Carbon + ESV / year")
with c3:
    st.metric("Carbon sequestration", f"{cr['tons']/1e6:.2f} Mt CO₂e", f"${cr['price']:.0f}/tonne")
with c4:
    st.metric("Net Primary Production", f"{npp:.0f} gC/m²/yr", f"ESV: {eco_val:.1f} Cr BDT")

st.markdown("<br>", unsafe_allow_html=True)

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["📈 NDVI Trend", "🗺️ Map", "📊 Charts", "🔮 Forecast"])

# ─────────────────────────────────────────────────────────────────────────────
# TAB 1 — NDVI Trend
# ─────────────────────────────────────────────────────────────────────────────
with tab1:
    fig = go.Figure()

    # historical line
    fig.add_trace(go.Scatter(
        x=ALL_YEARS, y=ndvis,
        mode="lines+markers",
        name="Historical NDVI",
        line=dict(color="#00c97a", width=2),
        marker=dict(size=5, color="#00c97a"),
        fill="tozeroy",
        fillcolor="rgba(0,201,122,0.07)",
    ))

    # forecast line
    fig.add_trace(go.Scatter(
        x=FUTURE_YEARS, y=f_ndvi,
        mode="lines+markers",
        name="Forecast 2025–2035",
        line=dict(color="#e84b4b", width=2, dash="dash"),
        marker=dict(size=5, color="#e84b4b"),
    ))

    # mean band
    fig.add_hline(y=mean_ndvi, line_dash="dot", line_color="#555",
                  annotation_text=f"Mean {mean_ndvi:.3f}", annotation_font_color="#888")
    fig.add_hrect(y0=mean_ndvi - std_ndvi, y1=mean_ndvi + std_ndvi,
                  fillcolor="rgba(0,201,122,0.05)", line_width=0)

    # selected year dot
    fig.add_trace(go.Scatter(
        x=[sel_year], y=[cur_ndvi],
        mode="markers",
        name=f"Selected: {sel_year}",
        marker=dict(size=14, color="#ffffff", symbol="circle",
                    line=dict(color="#00c97a", width=3)),
        showlegend=True,
    ))

    fig.update_layout(
        **PLOTLY_LAYOUT,
        height=380,
        xaxis_title="Year",
        yaxis_title="NDVI",
        yaxis_range=[0.08, 0.88],
        hovermode="x unified",
        annotations=[dict(
            text=f"Model R² = {r2:.3f}",
            xref="paper", yref="paper", x=0.01, y=0.97,
            font=dict(color="#555", size=11), showarrow=False,
        )],
    )
    st.plotly_chart(fig, use_container_width=True)

    # NDVI data table
    with st.expander("Show raw NDVI data"):
        df_show = pd.DataFrame({"Year": ALL_YEARS, "NDVI": ndvis})
        df_show["Land type"] = [TYPE_LAB[classify_ndvi(v, mean_ndvi, std_ndvi)] for v in ndvis]
        df_show["NPP (gC/m²/yr)"] = [round(calc_npp(v), 1) for v in ndvis]
        st.dataframe(df_show, use_container_width=True, hide_index=True)

# ─────────────────────────────────────────────────────────────────────────────
# TAB 2 — Map
# ─────────────────────────────────────────────────────────────────────────────
with tab2:
    lats, lons, texts, colors, sizes = [], [], [], [], []
    for dd in DISTRICTS:
        nv   = DIST_NDVI[dd["n"]][year_idx]
        mn   = float(np.mean(DIST_NDVI[dd["n"]]))
        sd   = float(np.std(DIST_NDVI[dd["n"]]))
        lct  = classify_ndvi(nv, mn, sd)
        col  = "#e84b4b" if dd["n"] == d["n"] else TYPE_COL[lct]
        sz   = max(8, min(25, dd["km2"] / 250))
        tip  = (f"<b>{dd['n']}</b> · {sel_year}<br>"
                f"NDVI: {nv:.3f}<br>Type: {TYPE_LAB[lct]}<br>Area: {dd['km2']:,} km²")
        lats.append(dd["lat"]); lons.append(dd["lng"])
        texts.append(tip); colors.append(col); sizes.append(sz)

    fig_map = go.Figure(go.Scattermapbox(
        lat=lats, lon=lons,
        mode="markers",
        marker=dict(size=sizes, color=colors, opacity=0.85),
        text=texts,
        hoverinfo="text",
    ))
    fig_map.update_layout(
        mapbox=dict(
            style="open-street-map",
            center=dict(lat=d["lat"], lon=d["lng"]),
            zoom=7,
        ),
        paper_bgcolor="#141414",
        margin=dict(l=0, r=0, t=0, b=0),
        height=480,
    )
    st.plotly_chart(fig_map, use_container_width=True)

    # legend
    cols_leg = st.columns(6)
    legend_items = [
        ("Dense vegetation", "#00c97a"),
        ("Vegetation",       "#7ec94a"),
        ("Cropland",         "#e8a530"),
        ("Wetland",          "#378add"),
        ("Urban",            "#888888"),
        ("Selected district","#e84b4b"),
    ]
    for col_leg, (lab, col) in zip(cols_leg, legend_items):
        col_leg.markdown(
            f"<div style='display:flex;align-items:center;gap:6px;font-size:12px;color:#ccc'>"
            f"<div style='width:12px;height:12px;border-radius:3px;background:{col};flex-shrink:0'></div>{lab}</div>",
            unsafe_allow_html=True,
        )

# ─────────────────────────────────────────────────────────────────────────────
# TAB 3 — Charts
# ─────────────────────────────────────────────────────────────────────────────
with tab3:
    row1c1, row1c2 = st.columns(2)

    # Carbon revenue bar
    with row1c1:
        carb_vals = [round(carb_rev(calc_npp(ndvis[i]), d["km2"], y)["crore"], 2)
                     for i, y in enumerate(ALL_YEARS)]
        bar_colors = ["#ffffff" if y == sel_year else "#00c97a" for y in ALL_YEARS]
        fig_c = go.Figure(go.Bar(
            x=ALL_YEARS, y=carb_vals, marker_color=bar_colors,
            marker_line_width=0, name="Carbon revenue",
        ))
        fig_c.update_layout(**PLOTLY_LAYOUT, height=280,
                            title=dict(text="Carbon Revenue (Crore BDT)", font_color="#cccccc"),
                            xaxis_title="Year", yaxis_title="Crore BDT")
        st.plotly_chart(fig_c, use_container_width=True)

    # Land cover donut
    with row1c2:
        lc_counts: dict = {}
        for v in ndvis:
            lct = classify_ndvi(v, mean_ndvi, std_ndvi)
            lc_counts[lct] = lc_counts.get(lct, 0) + 1
        fig_lc = go.Figure(go.Pie(
            labels=[TYPE_LAB[k] for k in lc_counts],
            values=list(lc_counts.values()),
            marker_colors=[TYPE_COL[k] for k in lc_counts],
            hole=0.45,
            textfont_color="#ffffff",
        ))
        fig_lc.update_layout(**PLOTLY_LAYOUT, height=280,
                             title=dict(text="Land Cover Distribution (all years)", font_color="#cccccc"))
        st.plotly_chart(fig_lc, use_container_width=True)

    row2c1, row2c2 = st.columns(2)

    # NPP line
    with row2c1:
        npp_vals = [round(calc_npp(v), 1) for v in ndvis]
        fig_npp = go.Figure()
        fig_npp.add_trace(go.Scatter(
            x=ALL_YEARS, y=npp_vals,
            mode="lines+markers",
            line=dict(color="#7ec94a", width=2),
            marker=dict(size=5),
            fill="tozeroy",
            fillcolor="rgba(126,201,74,0.08)",
            name="NPP",
        ))
        fig_npp.add_trace(go.Scatter(
            x=[sel_year], y=[npp_vals[year_idx]],
            mode="markers", name="Selected",
            marker=dict(size=12, color="#ffffff",
                        line=dict(color="#7ec94a", width=2)),
        ))
        fig_npp.update_layout(**PLOTLY_LAYOUT, height=280,
                              title=dict(text="Net Primary Production (gC/m²/yr)", font_color="#cccccc"),
                              xaxis_title="Year", yaxis_title="gC/m²/yr")
        st.plotly_chart(fig_npp, use_container_width=True)

    # Agricultural stress index
    with row2c2:
        stress_vals, stress_yrs = [], []
        for i in range(1, len(ALL_YEARS)):
            dn = (ndvis[i] - ndvis[i-1]) / ndvis[i-1] * 100
            r1 = EXRATES.get(ALL_YEARS[i], 122.48)
            r0 = EXRATES.get(ALL_YEARS[i-1], 122.48)
            de = (r1 - r0) / r0 * 100
            stress_vals.append(round(de - dn, 2))
            stress_yrs.append(ALL_YEARS[i])

        s_colors = ["#e84b4b" if v > 8 else "#e8a530" if v > 2 else "#00c97a" for v in stress_vals]
        fig_s = go.Figure(go.Bar(
            x=stress_yrs, y=stress_vals,
            marker_color=s_colors, marker_line_width=0,
            name="Stress index",
        ))
        fig_s.add_hline(y=8, line_dash="dash", line_color="#e84b4b",
                        annotation_text="High stress", annotation_font_color="#e84b4b")
        fig_s.add_hline(y=2, line_dash="dash", line_color="#e8a530",
                        annotation_text="Moderate stress", annotation_font_color="#e8a530")
        fig_s.update_layout(**PLOTLY_LAYOUT, height=280,
                            title=dict(text="Agricultural Stress Index", font_color="#cccccc"),
                            xaxis_title="Year", yaxis_title="Index")
        st.plotly_chart(fig_s, use_container_width=True)

# ─────────────────────────────────────────────────────────────────────────────
# TAB 4 — Forecast
# ─────────────────────────────────────────────────────────────────────────────
with tab4:
    rows = []
    for i, (yr, fn) in enumerate(zip(FUTURE_YEARS, f_ndvi)):
        n2  = calc_npp(fn)
        rev = carb_rev(n2, d["km2"], yr)
        ch  = round((fn - f_ndvi[i-1]) / f_ndvi[i-1] * 100, 1) if i > 0 else None
        lct = classify_ndvi(fn, mean_ndvi, std_ndvi)
        rows.append({
            "Year":              yr,
            "Forecast NDVI":     round(fn, 3),
            "Change %":          f"{ch:+.1f}%" if ch is not None else "—",
            "Carbon Rev (Cr BDT)": round(rev["crore"], 2),
            "USD Rate (৳)":      round(rev["rate"], 0),
            "Land type":         TYPE_LAB[lct],
        })

    df_fore = pd.DataFrame(rows)
    st.markdown(f"**Model R² = {r2:.3f}**  — Polynomial regression (degree 2) on 2010–2024 data")
    st.dataframe(df_fore, use_container_width=True, hide_index=True)

    # forecast chart
    fig_f = go.Figure()
    fig_f.add_trace(go.Scatter(
        x=ALL_YEARS, y=ndvis, mode="lines+markers",
        name="Historical", line=dict(color="#00c97a", width=2),
        marker=dict(size=5),
    ))
    fig_f.add_trace(go.Scatter(
        x=FUTURE_YEARS, y=f_ndvi, mode="lines+markers",
        name="Forecast", line=dict(color="#e84b4b", width=2, dash="dash"),
        marker=dict(size=5),
    ))
    fig_f.update_layout(
        **PLOTLY_LAYOUT, height=300,
        xaxis_title="Year", yaxis_title="NDVI",
        yaxis_range=[0.08, 0.88],
        hovermode="x unified",
    )
    st.plotly_chart(fig_f, use_container_width=True)

    # download
    st.download_button(
        "⬇️ Download forecast CSV",
        df_fore.to_csv(index=False),
        file_name=f"{d['n']}_forecast_2025_2035.csv",
        mime="text/csv",
    )
