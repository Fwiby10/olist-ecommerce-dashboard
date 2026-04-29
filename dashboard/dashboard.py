import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import folium
from streamlit_folium import st_folium

# ── Page config ──────────────────────────────────────────────
st.set_page_config(
    page_title="Olist E-Commerce Dashboard",
    page_icon="🛒",
    layout="wide",
)

# ── Custom CSS ───────────────────────────────────────────────
st.markdown("""
<style>
    .metric-card {
        background: #f8f9fa;
        border-radius: 10px;
        padding: 16px 20px;
        border-left: 4px solid #2563eb;
    }
    .metric-value { font-size: 1.8rem; font-weight: 700; color: #1e3a8a; }
    .metric-label { font-size: 0.85rem; color: #6b7280; margin-top: 2px; }
    .section-title {
        font-size: 1.1rem; font-weight: 600;
        color: #1e3a8a; margin-bottom: 4px;
    }
</style>
""", unsafe_allow_html=True)

# ── Load data ─────────────────────────────────────────────────
@st.cache_data
def load_data():
    rfm    = pd.read_csv("dashboard/main_data_rfm.csv")
    geo    = pd.read_csv("dashboard/main_data_geo.csv")
    monthly = pd.read_csv("dashboard/main_data_monthly.csv")
    return rfm, geo, monthly

rfm_df, geo_df, monthly_df = load_data()

SEGMENT_ORDER = [
    "Champions", "Loyal Customers", "Potential Loyalists",
    "New Customers", "At Risk", "Cant Lose Them", "Lost"
]
SEGMENT_COLOR = {
    "Champions":          "#1d4ed8",
    "Loyal Customers":    "#2563eb",
    "Potential Loyalists":"#60a5fa",
    "New Customers":      "#22c55e",
    "At Risk":            "#f59e0b",
    "Cant Lose Them":     "#ef4444",
    "Lost":               "#9ca3af",
}

# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:

    st.title("🛒 Olist Dashboard")
    st.caption("E-Commerce Public Dataset · 2017–2018")
    st.divider()

    page = st.radio(
        "Navigasi",
        ["📊 Overview", "👥 Segmentasi RFM", "🗺️ Distribusi Geografis"],
        label_visibility="collapsed",
    )

    st.divider()

    # Filter segmen (hanya untuk halaman RFM)
    if page == "👥 Segmentasi RFM":
        selected_segments = st.multiselect(
            "Filter Segmen",
            options=SEGMENT_ORDER,
            default=SEGMENT_ORDER,
        )
    else:
        selected_segments = SEGMENT_ORDER

    # Filter late rate minimum (untuk halaman Geo)
    if page == "🗺️ Distribusi Geografis":
        min_orders = st.slider(
            "Minimum order per state", 50, 500, 100, step=50
        )
    else:
        min_orders = 100

# ──────────────────────────────────────────────────────────────
# PAGE 1: OVERVIEW
# ──────────────────────────────────────────────────────────────
if page == "📊 Overview":
    st.title("📊 Overview — Olist E-Commerce 2017–2018")
    st.caption(
        "Ringkasan performa platform Olist berdasarkan data transaksi "
        "periode 2017–2018."
    )

    # KPI cards
    total_customers = len(rfm_df)
    total_revenue   = rfm_df["Monetary"].sum()
    avg_monetary    = rfm_df["Monetary"].mean()
    pct_late        = geo_df["late_orders"].sum() / geo_df["total_orders"].sum() * 100
    champions_pct   = (rfm_df["Segment"] == "Champions").mean() * 100

    c1, c2, c3, c4, c5 = st.columns(5)
    metrics = [
        (c1, f"{total_customers:,}", "Total Pelanggan Unik"),
        (c2, f"BRL {total_revenue:,.0f}", "Total Revenue"),
        (c3, f"BRL {avg_monetary:,.1f}", "Avg. Monetary / Pelanggan"),
        (c4, f"{pct_late:.1f}%", "Late Delivery Rate"),
        (c5, f"{champions_pct:.1f}%", "Porsi Champions"),
    ]
    for col, val, label in metrics:
        with col:
            st.markdown(
                f'<div class="metric-card">'
                f'<div class="metric-value">{val}</div>'
                f'<div class="metric-label">{label}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    st.divider()

    col_left, col_right = st.columns([1.2, 1])

    # Distribusi segmen (pie)
    with col_left:
        st.markdown('<div class="section-title">Distribusi Segmen Pelanggan</div>', unsafe_allow_html=True)
        seg_counts = rfm_df["Segment"].value_counts().reindex(SEGMENT_ORDER).dropna()
        colors = [SEGMENT_COLOR[s] for s in seg_counts.index]

        fig, ax = plt.subplots(figsize=(7, 4))
        wedges, texts, autotexts = ax.pie(
            seg_counts.values,
            labels=seg_counts.index,
            autopct="%1.1f%%",
            colors=colors,
            startangle=140,
            pctdistance=0.82,
            wedgeprops=dict(width=0.55),
        )
        for t in autotexts:
            t.set_fontsize(8)
        ax.set_title("Komposisi Segmen (% Pelanggan)", fontsize=11, fontweight="bold")
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

    # Monthly revenue trend
    with col_right:
        st.markdown('<div class="section-title">Tren Revenue Bulanan</div>', unsafe_allow_html=True)
        monthly_df["date"] = pd.to_datetime(
            monthly_df["year"].astype(str) + "-" + monthly_df["month"].astype(str) + "-01"
        )
        monthly_sorted = monthly_df.sort_values("date")

        fig2, ax2 = plt.subplots(figsize=(5.5, 4))
        ax2.fill_between(
            monthly_sorted["date"], monthly_sorted["price"],
            alpha=0.25, color="#2563eb"
        )
        ax2.plot(
            monthly_sorted["date"], monthly_sorted["price"],
            color="#2563eb", linewidth=2, marker="o", markersize=4
        )
        ax2.yaxis.set_major_formatter(mticker.FuncFormatter(
            lambda x, _: f"BRL {x/1e3:.0f}K"
        ))
        ax2.set_xlabel("")
        ax2.set_title("Revenue per Bulan (BRL)", fontsize=11, fontweight="bold")
        ax2.tick_params(axis="x", rotation=30, labelsize=8)
        sns.despine(ax=ax2)
        plt.tight_layout()
        st.pyplot(fig2)
        plt.close()

    # Insight box
    st.info(
        "💡 **Key Insight**: Segmen **Lost** dan **New Customers** mendominasi "
        "jumlah pelanggan, mencerminkan rendahnya retensi. Segmen **Champions** "
        "meskipun kecil, menyumbang porsi revenue terbesar — pola khas Pareto."
    )

# ──────────────────────────────────────────────────────────────
# PAGE 2: SEGMENTASI RFM
# ──────────────────────────────────────────────────────────────
elif page == "👥 Segmentasi RFM":
    st.title("👥 Segmentasi Pelanggan — RFM Analysis")
    st.caption(
        "Segmentasi 93.082 pelanggan unik Olist berdasarkan "
        "Recency, Frequency, dan Monetary value."
    )

    filtered = rfm_df[rfm_df["Segment"].isin(selected_segments)]

    if filtered.empty:
        st.warning("Pilih minimal satu segmen di sidebar.")
        st.stop()

    # Segment summary table
    seg_summary = (
        filtered.groupby("Segment")
        .agg(
            Jumlah_Pelanggan=("Segment", "count"),
            Avg_Recency=("Recency", "mean"),
            Avg_Frequency=("Frequency", "mean"),
            Avg_Monetary=("Monetary", "mean"),
            Total_Revenue=("Monetary", "sum"),
        )
        .round(2)
    )
    seg_summary["% Pelanggan"] = (
        seg_summary["Jumlah_Pelanggan"] / len(rfm_df) * 100
    ).round(2)
    seg_summary["% Revenue"] = (
        seg_summary["Total_Revenue"] / rfm_df["Monetary"].sum() * 100
    ).round(2)
    seg_summary = seg_summary.sort_values("Total_Revenue", ascending=False)

    st.dataframe(
        seg_summary.style.format({
            "Avg_Recency": "{:.1f}",
            "Avg_Frequency": "{:.2f}",
            "Avg_Monetary": "BRL {:.2f}",
            "Total_Revenue": "BRL {:,.0f}",
            "% Pelanggan": "{:.2f}%",
            "% Revenue": "{:.2f}%",
        }).background_gradient(subset=["% Revenue"], cmap="Blues"),
        use_container_width=True,
    )

    st.divider()

    col1, col2 = st.columns(2)

    # Bar chart: jumlah pelanggan & revenue per segmen
    with col1:
        st.markdown('<div class="section-title">Jumlah Pelanggan per Segmen</div>', unsafe_allow_html=True)
        seg_plot = seg_summary.reindex(
            [s for s in SEGMENT_ORDER if s in seg_summary.index]
        )
        colors = [SEGMENT_COLOR[s] for s in seg_plot.index]

        fig, ax = plt.subplots(figsize=(6, 4))
        bars = ax.barh(
            seg_plot.index[::-1],
            seg_plot["Jumlah_Pelanggan"][::-1],
            color=colors[::-1],
        )
        ax.bar_label(bars, labels=[f"{v:,.0f}" for v in seg_plot["Jumlah_Pelanggan"][::-1]], padding=4, fontsize=8)        
        ax.set_xlabel("Jumlah Pelanggan")
        ax.set_title("Pelanggan per Segmen", fontsize=11, fontweight="bold")
        sns.despine(ax=ax)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

    with col2:
        st.markdown('<div class="section-title">Total Revenue per Segmen</div>', unsafe_allow_html=True)
        fig2, ax2 = plt.subplots(figsize=(6, 4))
        rev_sorted = seg_plot.sort_values("Total_Revenue")
        colors2 = [SEGMENT_COLOR[s] for s in rev_sorted.index]
        bars2 = ax2.barh(
            rev_sorted.index,
            rev_sorted["Total_Revenue"],
            color=colors2,
        )
        ax2.xaxis.set_major_formatter(
            mticker.FuncFormatter(lambda x, _: f"{x/1e6:.1f}M")
        )
        ax2.bar_label(
            bars2,
            labels=[f"{v/1e6:.2f}M" for v in rev_sorted["Total_Revenue"]],
            padding=4, fontsize=8,
        )
        ax2.set_xlabel("Revenue (BRL Juta)")
        ax2.set_title("Revenue per Segmen", fontsize=11, fontweight="bold")

        sns.despine(ax=ax2)
        plt.tight_layout()
        st.pyplot(fig2)
        plt.close()

    st.divider()

    # RFM box stats
    st.markdown('<div class="section-title">Distribusi RFM per Segmen (Boxplot)</div>', unsafe_allow_html=True)
    metric_choice = st.selectbox("Pilih metrik:", ["Recency", "Monetary"])
    fig3, ax3 = plt.subplots(figsize=(10, 4))
    seg_order_filtered = [s for s in SEGMENT_ORDER if s in filtered["Segment"].unique()]
    
    sns.boxplot(
    data=filtered,
    x="Segment",
    y=metric_choice,
    order=seg_order_filtered,
    ax=ax3,
    showfliers=False,
    color="#dbeafe",
    medianprops=dict(color="#1d4ed8", linewidth=2),
    )

    ax3.set_title(f"Distribusi {metric_choice} per Segmen", fontsize=11, fontweight="bold")
    ax3.set_xlabel("Segmen")
    plt.xticks(rotation=20)
    sns.despine(ax=ax3)
    plt.tight_layout()
    st.pyplot(fig3)
    plt.close()

    st.info(
        "💡 **Interpretasi**: Champions memiliki Recency rendah (transaksi baru), "
        "Frequency tinggi, dan Monetary tinggi. Segmen Lost cenderung sebaliknya — "
        "transaksi terakhir sudah lama dan nilai belanjanya rendah."
    )

# ──────────────────────────────────────────────────────────────
# PAGE 3: DISTRIBUSI GEOGRAFIS
# ──────────────────────────────────────────────────────────────
elif page == "🗺️ Distribusi Geografis":
    st.title("🗺️ Distribusi Geografis & Performa Pengiriman")
    st.caption(
        "Analisis volume pesanan dan keterlambatan pengiriman "
        "per negara bagian (state) Brazil, periode 2017–2018."
    )

    geo_filtered = geo_df[geo_df["total_orders"] >= min_orders].copy()

    # KPI row
    c1, c2, c3 = st.columns(3)
    with c1:
        total_late = geo_df["late_orders"].sum()
        total_ord  = geo_df["total_orders"].sum()
        st.markdown(
            f'<div class="metric-card">'
            f'<div class="metric-value">{total_late / total_ord * 100:.1f}%</div>'
            f'<div class="metric-label">Overall Late Rate</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with c2:
        worst_state = geo_filtered.loc[geo_filtered["late_rate"].idxmax(), "customer_state"]
        worst_rate  = geo_filtered["late_rate"].max()
        st.markdown(
            f'<div class="metric-card">'
            f'<div class="metric-value">{worst_state} ({worst_rate:.1f}%)</div>'
            f'<div class="metric-label">State dengan Late Rate Tertinggi</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with c3:
        top_state = geo_df.loc[geo_df["total_orders"].idxmax(), "customer_state"]
        top_orders = geo_df["total_orders"].max()
        st.markdown(
            f'<div class="metric-card">'
            f'<div class="metric-value">{top_state} ({top_orders:,})</div>'
            f'<div class="metric-label">State dengan Order Terbanyak</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.divider()

    col_map, col_bar = st.columns([1.4, 1])

    # Folium map
    with col_map:
        st.markdown('<div class="section-title">Peta Late Rate per State</div>', unsafe_allow_html=True)
        m = folium.Map(location=[-15.0, -52.0], zoom_start=4, tiles="CartoDB positron")

        for _, row in geo_filtered.dropna(subset=["lat", "lng"]).iterrows():
            if row["late_rate"] > 15:
                color = "#ef4444"
            elif row["late_rate"] > 10:
                color = "#f59e0b"
            else:
                color = "#22c55e"

            radius = max(6, min(30, row["total_orders"] / 500))

            folium.CircleMarker(
                location=[row["lat"], row["lng"]],
                radius=radius,
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.7,
                popup=folium.Popup(
                    f"<b>{row['customer_state']}</b><br>"
                    f"Total Order: {row['total_orders']:,}<br>"
                    f"Late Rate: {row['late_rate']:.1f}%<br>"
                    f"Avg Delay: {row['avg_delay']:.1f} hari",
                    max_width=200,
                ),
                tooltip=f"{row['customer_state']} — {row['late_rate']:.1f}%",
            ).add_to(m)

        # Legend
        legend_html = """
        <div style="position:fixed;bottom:30px;left:30px;z-index:9999;
             background:white;padding:10px;border-radius:8px;
             border:2px solid #ccc;font-size:12px;">
            <b>Late Rate</b><br>
            <span style="color:#ef4444">●</span> &gt;15% (Tinggi)<br>
            <span style="color:#f59e0b">●</span> 10–15% (Sedang)<br>
            <span style="color:#22c55e">●</span> &lt;10% (Rendah)<br>
            <i>Ukuran = Volume pesanan</i>
        </div>
        """
        m.get_root().html.add_child(folium.Element(legend_html))
        st_folium(m, width=600, height=420)

    # Bar chart top 10 late rate
    with col_bar:
        st.markdown('<div class="section-title">Top 10 State — Late Rate Tertinggi</div>', unsafe_allow_html=True)
        top10 = geo_filtered.nlargest(10, "late_rate").sort_values("late_rate")

        bar_colors = [
            "#ef4444" if r > 15 else "#f59e0b" if r > 10 else "#22c55e"
            for r in top10["late_rate"]
        ]

        fig, ax = plt.subplots(figsize=(5.5, 4.5))
        bars = ax.barh(top10["customer_state"], top10["late_rate"], color=bar_colors)
        ax.bar_label(bars, fmt="%.1f%%", padding=4, fontsize=8)
        ax.axvline(
            geo_df["late_orders"].sum() / geo_df["total_orders"].sum() * 100,
            color="#6b7280", linestyle="--", linewidth=1.2, label="Rata-rata nasional"
        )
        ax.set_xlabel("Late Rate (%)")
        ax.set_title("Top 10 Late Rate per State", fontsize=11, fontweight="bold")
        ax.legend(fontsize=8)
        sns.despine(ax=ax)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

        st.markdown('<div class="section-title">Volume Order per State (Top 10)</div>', unsafe_allow_html=True)
        top10_vol = geo_df.nlargest(10, "total_orders").sort_values("total_orders")
        fig2, ax2 = plt.subplots(figsize=(5.5, 4))
        bars2 = ax2.barh(
            top10_vol["customer_state"], top10_vol["total_orders"],
            color="#2563eb"
        )
        ax2.bar_label(bars2, labels=[f"{v:,.0f}" for v in top10_vol["total_orders"]], padding=4, fontsize=8)
        ax2.set_xlabel("Total Order")
        ax2.set_title("Volume Order per State", fontsize=11, fontweight="bold")
        sns.despine(ax=ax2)
        plt.tight_layout()
        st.pyplot(fig2)
        plt.close()

    st.info(
        "💡 **Interpretasi**: State AL (Alagoas), MA (Maranhão), dan SE (Sergipe) "
        "memiliki late rate tertinggi (>15%), berkorelasi dengan jarak geografis "
        "yang jauh dari pusat distribusi utama di SP. State SP sendiri mendominasi "
        "volume order namun memiliki late rate yang relatif rendah."
    )

# ── Footer ────────────────────────────────────────────────────
st.divider()
st.caption(
    "📦 Olist E-Commerce Public Dataset · "
    "Analisis oleh Fadhiil Wibysono · Dicoding Fundamental Analisis Data"
)
