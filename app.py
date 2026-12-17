import os
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st

st.set_page_config(
    page_title="Bangladesh Rice Blast GxE Analysis",
    page_icon="🌾",
    layout="wide",
)

STATIONS = pd.DataFrame(
    [
        ("Gazipur_BRRI_HQ", "Gazipur", "AEZ-28", "Terrace", 23.9917, 90.4090, 0.15, 0.30),
        ("Cumilla_BRRI_RS", "Cumilla", "AEZ-19", "Floodplain", 23.4607, 91.1809, 0.48, 0.15),
        ("Sunamganj_Haor", "Sunamganj", "AEZ-21", "Haor", 25.0658, 91.3950, 0.72, -0.25),
        ("Habiganj_BRRI_RS", "Habiganj", "AEZ-20", "Haor_Fringe", 24.3745, 91.4155, 0.58, -0.10),
        ("Rangpur_BRRI_RS", "Rangpur", "AEZ-03", "Floodplain", 25.7439, 89.2752, 0.28, 0.20),
        ("Bogura_Barind", "Bogura", "AEZ-25", "Barind", 24.8465, 89.3773, -0.20, 0.40),
        ("Rajshahi_BRRI_RS", "Rajshahi", "AEZ-11", "Drought_Prone", 24.3745, 88.6042, -0.42, 0.25),
        ("Barishal_BRRI_RS", "Barishal", "AEZ-13", "Tidal_Coastal", 22.7010, 90.3535, 0.35, -0.05),
    ],
    columns=["station", "district", "aez_id", "ecosystem", "lat", "lon", "env_p", "env_y"],
)

VARIETIES = pd.DataFrame(
    [
        ("BRRI_dhan28", "Legacy_Mega", 0.95, 6.0),
        ("BRRI_dhan29", "Legacy_Mega", 0.55, 7.1),
        ("BRRI_dhan88", "New_Short", 0.05, 6.9),
        ("BRRI_dhan89", "New_Long", -0.25, 7.7),
        ("BRRI_dhan92", "New_Long", -0.45, 7.9),
        ("BRRI_dhan96", "New_Short", -0.15, 7.0),
        ("BRRI_dhan100", "New_Zinc", -0.50, 7.4),
        ("BRRI_dhan102", "New_Zinc_Long", -0.55, 7.8),
    ],
    columns=["genotype", "variety_group", "res", "base_y"],
)


@st.cache_data(ttl=3600, show_spinner="Fetching weather data from Open-Meteo Archive API...")
def fetch_weather_bfi(start_date: str, end_date: str) -> pd.DataFrame:
    rows = []
    for _, st_row in STATIONS.iterrows():
        url = (
            f"https://archive-api.open-meteo.com/v1/archive"
            f"?latitude={st_row['lat']:.4f}&longitude={st_row['lon']:.4f}"
            f"&start_date={start_date}&end_date={end_date}"
            f"&daily=temperature_2m_mean,temperature_2m_min,"
            f"relative_humidity_2m_mean,precipitation_sum&timezone=Asia%2FDhaka"
        )
        try:
            resp = requests.get(url, timeout=15)
            resp.raise_for_status()
            daily = resp.json()["daily"]
            w = pd.DataFrame(
                {
                    "station": st_row["station"],
                    "t_mean": daily["temperature_2m_mean"],
                    "t_min": daily["temperature_2m_min"],
                    "rh_mean": daily["relative_humidity_2m_mean"],
                    "rain_mm": daily["precipitation_sum"],
                }
            )
            favorable = ((w["t_mean"].between(20, 28)) & (w["rh_mean"] >= 80)) | (
                (w["t_min"].between(18, 24)) & (w["rain_mm"] >= 2)
            )
            rows.append(
                {
                    "station": st_row["station"],
                    "district": st_row["district"],
                    "aez_id": st_row["aez_id"],
                    "ecosystem": st_row["ecosystem"],
                    "mean_t_boro": round(float(w["t_mean"].mean()), 2),
                    "mean_rh_boro": round(float(w["rh_mean"].mean()), 1),
                    "total_rain_mm": round(float(w["rain_mm"].sum()), 1),
                    "bfi_pct": round(float(100 * favorable.mean()), 1),
                    "lat": st_row["lat"],
                    "lon": st_row["lon"],
                }
            )
        except Exception:
            rows.append(
                {
                    "station": st_row["station"],
                    "district": st_row["district"],
                    "aez_id": st_row["aez_id"],
                    "ecosystem": st_row["ecosystem"],
                    "mean_t_boro": np.nan,
                    "mean_rh_boro": np.nan,
                    "total_rain_mm": np.nan,
                    "bfi_pct": np.nan,
                    "lat": st_row["lat"],
                    "lon": st_row["lon"],
                }
            )
    return pd.DataFrame(rows).sort_values("bfi_pct", ascending=False).reset_index(drop=True)


@st.cache_data
def simulate_trial_data(seed: int = 202602) -> tuple[pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    dats = [40, 47, 54, 61, 68, 75]

    gxe_map = {
        (s, g): rng.normal(0, 0.24)
        for s in STATIONS["station"]
        for g in VARIETIES["genotype"]
    }

    plot_records = []
    long_records = []
    plot_idx = 1

    for _, s_row in STATIONS.iterrows():
        for blk in ["R1", "R2", "R3"]:
            blk_eff = rng.normal(0, 0.11)
            for _, v_row in VARIETIES.iterrows():
                plot_id = f"BD{plot_idx:03d}"
                plot_idx += 1
                gxe = gxe_map[(s_row["station"], v_row["genotype"])]
                pressure = s_row["env_p"] + v_row["res"] + gxe + blk_eff
                k_max = np.clip(38 + 19 * pressure + rng.normal(0, 2.8), 6, 90)
                r_rate = np.clip(0.13 + 0.024 * pressure + rng.normal(0, 0.01), 0.05, 0.26)
                t_mid = np.clip(58 - 2.3 * pressure + rng.normal(0, 1.2), 48, 68)

                sevs = []
                for dat in dats:
                    raw = k_max / (1 + np.exp(-r_rate * (dat - t_mid))) + rng.normal(0, 1.0)
                    sevs.append(round(float(np.clip(raw, 0.2, 96)), 2))
                sevs = np.maximum.accumulate(sevs)

                audpc = float(np.trapezoid(sevs, dats))
                raudpc = audpc / (100.0 * (dats[-1] - dats[0]))
                yield_t_ha = round(
                    float(max(2.5, v_row["base_y"] + s_row["env_y"] - 2.6 * raudpc - 0.25 * gxe + rng.normal(0, 0.22))),
                    2,
                )

                plot_records.append(
                    {
                        "plot_id": plot_id,
                        "station": s_row["station"],
                        "district": s_row["district"],
                        "aez_id": s_row["aez_id"],
                        "ecosystem": s_row["ecosystem"],
                        "block": blk,
                        "genotype": v_row["genotype"],
                        "variety_group": v_row["variety_group"],
                        "final_sev": float(sevs[-1]),
                        "audpc": round(audpc, 2),
                        "raudpc": round(raudpc, 4),
                        "yield_t_ha": yield_t_ha,
                    }
                )
                for dat, sev in zip(dats, sevs):
                    long_records.append(
                        {
                            "plot_id": plot_id,
                            "station": s_row["station"],
                            "district": s_row["district"],
                            "aez_id": s_row["aez_id"],
                            "ecosystem": s_row["ecosystem"],
                            "block": blk,
                            "genotype": v_row["genotype"],
                            "variety_group": v_row["variety_group"],
                            "dat": dat,
                            "severity_pct": float(sev),
                            "yield_t_ha": yield_t_ha,
                        }
                    )

    return pd.DataFrame(long_records), pd.DataFrame(plot_records)


st.title("🌾 Bangladesh Rice Blast GxE & BFI Dashboard")
st.caption("Genotype-by-Environment (GxE) interaction & Blast Favorable Index across 8 Bangladesh AEZ / BRRI stations")

with st.sidebar:
    st.header("Controls")
    start_date = st.text_input("Boro Start Date", "2024-02-15")
    end_date = st.text_input("Boro End Date", "2024-04-30")
    selected_stations = st.multiselect(
        "Filter AEZ Stations",
        options=STATIONS["station"].tolist(),
        default=STATIONS["station"].tolist(),
    )
    selected_varieties = st.multiselect(
        "Filter Varieties",
        options=VARIETIES["genotype"].tolist(),
        default=VARIETIES["genotype"].tolist(),
    )

weather_bfi = fetch_weather_bfi(start_date, end_date)
df_long, plot_audpc = simulate_trial_data()

df_filt = df_long[df_long["station"].isin(selected_stations) & df_long["genotype"].isin(selected_varieties)]
audpc_filt = plot_audpc[plot_audpc["station"].isin(selected_stations) & plot_audpc["genotype"].isin(selected_varieties)]

col1, col2, col3, col4 = st.columns(4)
col1.metric("Stations", len(selected_stations))
col2.metric("Varieties", len(selected_varieties))
col3.metric("Mean rAUDPC", f"{audpc_filt['raudpc'].mean():.3f}" if len(audpc_filt) else "N/A")
col4.metric("Mean Grain Yield", f"{audpc_filt['yield_t_ha'].mean():.2f} t/ha" if len(audpc_filt) else "N/A")

tab1, tab2, tab3, tab4 = st.tabs(
    ["🌦️ Weather & BFI", "📈 Disease Progress", "🧬 GxE & Yield Biplot", "🗺️ AEZ Map & R Figures"]
)

with tab1:
    st.subheader("Boro Season Weather & Blast Favorable Index (Open-Meteo Archive)")
    w_disp = weather_bfi[weather_bfi["station"].isin(selected_stations)]
    st.dataframe(w_disp[["station", "district", "aez_id", "ecosystem", "mean_t_boro", "mean_rh_boro", "total_rain_mm", "bfi_pct"]], use_container_width=True)
    if w_disp["bfi_pct"].notna().any():
        fig_bfi = px.bar(
            w_disp,
            x="station",
            y="bfi_pct",
            color="bfi_pct",
            color_continuous_scale="YlOrRd",
            title="Blast Favorable Index (%) by Station",
            labels={"bfi_pct": "BFI (%)", "station": "Station"},
        )
        st.plotly_chart(fig_bfi, use_container_width=True)

with tab2:
    st.subheader("Boro Rice Blast Disease Progress Across Stations")
    prog = df_filt.groupby(["station", "aez_id", "genotype", "dat"], as_index=False)["severity_pct"].mean()
    prog["station_label"] = prog["station"] + " (" + prog["aez_id"] + ")"
    fig_prog = px.line(
        prog,
        x="dat",
        y="severity_pct",
        color="genotype",
        facet_col="station_label",
        facet_col_wrap=4,
        markers=True,
        title="Blast Severity (%) Over Days After Transplanting (DAT)",
        labels={"dat": "DAT", "severity_pct": "Severity (%)", "genotype": "Variety"},
        height=650,
    )
    st.plotly_chart(fig_prog, use_container_width=True)

with tab3:
    st.subheader("Variety Performance Summary & GGE Biplot (Yield)")
    summary = (
        audpc_filt.groupby(["genotype", "variety_group"], as_index=False)
        .agg(
            mean_final_sev=("final_sev", "mean"),
            mean_audpc=("audpc", "mean"),
            mean_raudpc=("raudpc", "mean"),
            mean_yield=("yield_t_ha", "mean"),
        )
        .sort_values("mean_raudpc")
    )
    summary["mean_final_sev"] = summary["mean_final_sev"].round(1)
    summary["mean_audpc"] = summary["mean_audpc"].round(1)
    summary["mean_raudpc"] = summary["mean_raudpc"].round(3)
    summary["mean_yield"] = summary["mean_yield"].round(2)
    st.dataframe(summary, use_container_width=True)

    # GGE Biplot via SVD on environment-centered yield matrix
    mat = plot_audpc.pivot_table(index="genotype", columns="station", values="yield_t_ha", aggfunc="mean")
    env_centered = mat - mat.mean(axis=0)
    U, S, Vt = np.linalg.svd(env_centered.values, full_matrices=False)
    var_exp = (S**2) / np.sum(S**2) * 100
    gen_scores = U[:, :2] * np.sqrt(S[:2])
    env_scores = Vt[:2, :].T * np.sqrt(S[:2])

    fig_gge = go.Figure()
    for i, env in enumerate(mat.columns):
        fig_gge.add_trace(
            go.Scatter(
                x=[0, env_scores[i, 0]],
                y=[0, env_scores[i, 1]],
                mode="lines+text",
                text=["", env],
                textposition="top center",
                line=dict(color="rgba(200, 60, 60, 0.6)", width=1.5),
                name=env,
                showlegend=False,
            )
        )
    fig_gge.add_trace(
        go.Scatter(
            x=gen_scores[:, 0],
            y=gen_scores[:, 1],
            mode="markers+text",
            text=mat.index,
            textposition="bottom center",
            marker=dict(size=10, color="#1f77b4"),
            name="Genotypes",
        )
    )
    fig_gge.update_layout(
        title=f"GGE Biplot (Yield) — PC1 ({var_exp[0]:.1f}%) vs PC2 ({var_exp[1]:.1f}%)",
        xaxis_title=f"PC1 ({var_exp[0]:.1f}%)",
        yaxis_title=f"PC2 ({var_exp[1]:.1f}%)",
        height=550,
    )
    st.plotly_chart(fig_gge, use_container_width=True)

with tab4:
    st.subheader("Bangladesh Multi-AEZ Blast Pressure & Top Varieties")
    aez_win = (
        plot_audpc.groupby(["station", "district", "aez_id", "genotype"], as_index=False)
        .agg(mean_y=("yield_t_ha", "mean"), mean_r=("raudpc", "mean"))
    )
    best_idx = aez_win.groupby("station")["mean_y"].idxmax()
    best_df = aez_win.loc[best_idx, ["station", "genotype", "mean_y"]].rename(
        columns={"genotype": "best_var", "mean_y": "best_y"}
    )
    aez_summary = (
        aez_win.groupby(["station", "district", "aez_id"], as_index=False)["mean_r"]
        .mean()
        .rename(columns={"mean_r": "aez_raudpc"})
        .merge(best_df, on="station")
        .merge(STATIONS[["station", "lat", "lon"]], on="station")
    )
    aez_summary["best_y"] = aez_summary["best_y"].round(2)
    aez_summary["aez_raudpc"] = aez_summary["aez_raudpc"].round(3)

    fig_map = px.scatter_map(
        aez_summary,
        lat="lat",
        lon="lon",
        size="aez_raudpc",
        color="aez_raudpc",
        hover_name="district",
        hover_data={"aez_id": True, "best_var": True, "best_y": True, "lat": False, "lon": False},
        color_continuous_scale="Inferno_r",
        zoom=5.7,
        center={"lat": 24.0, "lon": 90.3},
        map_style="carto-positron",
        height=550,
        title="Bangladesh AEZ Rice Blast Pressure (Mean rAUDPC) & Best Performing Variety",
    )
    st.plotly_chart(fig_map, use_container_width=True)

    st.subheader("Original R Notebook Figures")
    fig_dir = os.path.join(os.path.dirname(__file__), "figures")
    c1, c2, c3 = st.columns(3)
    for col, fname, cap in [
        (c1, "fig1_cell3.png", "Disease Progress (R)"),
        (c2, "fig2_cell5.png", "GGE Biplot (R)"),
        (c3, "fig3_cell5.png", "Bangladesh AEZ Map (R)"),
    ]:
        fpath = os.path.join(fig_dir, fname)
        if os.path.exists(fpath):
            col.image(fpath, caption=cap, use_container_width=True)
