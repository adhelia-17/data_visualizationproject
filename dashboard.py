import pandas as pd
import numpy as np
import plotly.express as px
import plotly.io as pio
import plotly.graph_objects as go
import plotly.colors as pc

COLOR_L1 = "#dc2626"      
COLOR_L2_YEAR = "#2563eb" 
COLOR_L2_SUM = "#16a34a"   
COLOR_SLOPE = "#7c3aed"   
COLOR_GAP = "#f59e0b"     

def color_by_height(values, scale):
    v = np.array(values)
    if v.max() == v.min():
        return [scale[len(scale)//2]] * len(v)
    v_norm = (v - v.min()) / (v.max() - v.min())
    return [scale[int(i * (len(scale) - 1))] for i in v_norm]


pc.sequential.Reds     # Level 1
pc.sequential.Blues    # Level 2 yearly
pc.sequential.Greens   # Level 2 sum
pc.sequential.Purples  # slope
pc.sequential.Oranges  # gap

pio.templates.default = "plotly_white"

df_lvl1 = pd.read_excel("dataset/Level_1.xlsx")
df_lvl2 = pd.read_excel("dataset/Level_2.xlsx")

x1 = pd.to_numeric(df_lvl1["air_quality"], errors="coerce").dropna()
x1 = x1[x1 <= x1.quantile(0.99)]
c1, b1 = np.histogram(x1, bins=40)
m1 = (b1[:-1] + b1[1:]) / 2
bar_width = (m1[1] - m1[0]) * 0.95
colors_l1 = color_by_height(c1, pc.sequential.Reds)

fig_l1 = go.Figure(
    go.Bar(
        x=m1,
        y=c1,
        width=bar_width,
        marker=dict(
            color=colors_l1,
            line=dict(width=0)
        )
    )
)

fig_l1.update_layout(
    title="Distribusi Air Quality Co-Benefit Index<br><sup>Seluruh UK Small Areas</sup>",
    bargap=0,
    xaxis=dict(showgrid=False),
    yaxis=dict(showgrid=False),
    showlegend=False,
    template="plotly_white"
)


df_air_lvl2 = df_lvl2[df_lvl2["co-benefit_type"] == "air_quality"]
year_cols = [c for c in df_air_lvl2.columns if isinstance(c, int)]

vals_year = pd.to_numeric(df_air_lvl2[year_cols].values.flatten(), errors="coerce")
vals_year = vals_year[vals_year <= np.nanquantile(vals_year, 0.99)]
c2, b2 = np.histogram(vals_year, bins=40)
m2 = (b2[:-1] + b2[1:]) / 2
bar_width = (m2[1] - m2[0]) * 0.95
colors_l2_year = color_by_height(c2, pc.sequential.Blues)

fig_l2_year = go.Figure(
    go.Bar(
        x=m2,
        y=c2,
        width=bar_width,
        marker=dict(
            color=colors_l2_year,
            line=dict(width=0)
        )
    )
)

fig_l2_year.update_layout(
    title="Distribusi Air Quality Tahunan 2025–2050<br><sup>Seluruh UK Small Areas</sup>",
    bargap=0,
    xaxis=dict(showgrid=False),
    yaxis=dict(showgrid=False),
    showlegend=False,
    template="plotly_white"
)

vals_sum = pd.to_numeric(df_air_lvl2["sum"], errors="coerce").dropna()
vals_sum = vals_sum[vals_sum <= vals_sum.quantile(0.99)]

c3, b3 = np.histogram(vals_sum, bins=40)
m3 = (b3[:-1] + b3[1:]) / 2
bar_width = (m3[1] - m3[0]) * 0.95

colors_l2_sum = color_by_height(c3, pc.sequential.Greens)

fig_l2_sum = go.Figure(
    go.Bar(
        x=m3,
        y=c3,
        width=bar_width,
        marker=dict(
            color=colors_l2_sum,
            line=dict(width=0)
        )
    )
)

fig_l2_sum.update_layout(
    title="Distribusi Air Quality SUM (2025–2050)<br><sup>Seluruh UK Small Areas</sup>",
    bargap=0,
    xaxis=dict(showgrid=False),
    yaxis=dict(showgrid=False),
    showlegend=False,
    template="plotly_white"
)


df_air_lvl2_wide = df_air_lvl2[["small_area", "sum"] + year_cols].rename(
    columns={"sum": "total"}
)
df_master = df_lvl1.merge(df_air_lvl2_wide, on="small_area", how="left")

ts = df_master[year_cols].apply(pd.to_numeric, errors="coerce")
Y = ts.to_numpy(dtype=float)
x = np.arange(len(year_cols))
xc = x - x.mean()
den = np.sum(xc**2)
ym = np.nanmean(Y, axis=1, keepdims=True)

df_master["slope"] = np.nansum((Y - ym) * xc, axis=1) / den
df_master["gap"] = ts.max(axis=1) - ts.min(axis=1)

x_mean = df_master["total"].mean()
y_mean = df_master["slope"].mean()

fig_quad = px.scatter(
    df_master,
    x="total",
    y="slope",
    color="total",
    color_continuous_scale="Greens",
    opacity=0.65,
    title="Quadrant Analysis: Total vs Trend (Air Quality)",
)
fig_quad.add_vline(x=x_mean, line_dash="dash", line_color="#475569")
fig_quad.add_hline(y=y_mean, line_dash="dash", line_color="#475569")
fig_quad.update_layout(
    xaxis=dict(title="Air Quality SUM (2025–2050)", showgrid=False),
    yaxis=dict(title="Trend (Slope 2025–2050)", showgrid=False),
)

slope_vals = df_master["slope"].dropna()
slope_vals = slope_vals[slope_vals <= slope_vals.quantile(0.99)]
c4, b4 = np.histogram(slope_vals, bins=40)
m4 = (b4[:-1] + b4[1:]) / 2
bar_width = (m4[1] - m4[0]) * 0.95
colors_slope = color_by_height(c4, pc.sequential.Purples)

fig_slope = go.Figure(
    go.Bar(
        x=m4,
        y=c4,
        width=bar_width,
        marker=dict(
            color=colors_slope,
            line=dict(width=0)
        )
    )
)

fig_slope.update_layout(
    title="Distribusi Trend (Slope) Air Quality",
    bargap=0,
    xaxis=dict(showgrid=False),
    yaxis=dict(showgrid=False),
    showlegend=False,
    template="plotly_white"
)


gap_vals = df_master["gap"].dropna()
gap_vals = gap_vals[gap_vals <= gap_vals.quantile(0.99)]
c5, b5 = np.histogram(gap_vals, bins=40)
m5 = (b5[:-1] + b5[1:]) / 2
bar_width = (m5[1] - m5[0]) * 0.95
colors_gap = color_by_height(c5, pc.sequential.Oranges)

fig_gap = go.Figure(
    go.Bar(
        x=m5,
        y=c5,
        width=bar_width,
        marker=dict(
            color=colors_gap,
            line=dict(width=0)
        )
    )
)

fig_gap.update_layout(
    title="Distribusi Gap Antar Tahun Air Quality",
    bargap=0,
    xaxis=dict(showgrid=False),
    yaxis=dict(showgrid=False),
    showlegend=False,
    template="plotly_white"
)

html = f"""
<html>
<head>
<style>
body {{
    background: #f6f7fb;
    font-family: Inter, Arial, sans-serif;
    margin: 24px;
}}

.header {{
    background-image: url("assets/header.png");
    background-size: cover;
    background-position: center;
    height: 420px;
    border-radius: 22px;
    margin-bottom: 64px;
}}

h2 {{
    margin-top: 48px;
    margin-bottom: 16px;
}}

.grid {{
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 24px;
}}

.card {{
    background: white;
    padding: 20px;
    border-radius: 18px;
    box-shadow: 0 10px 25px rgba(0,0,0,0.08);
}}
</style>
</head>

<body>

<div class="header"></div>

<h2>LEVEL 1 — SPATIAL DISTRIBUTION</h2>
<div class="card">
{fig_l1.to_html(full_html=False, include_plotlyjs="cdn")}
</div>

<h2>LEVEL 2 — TEMPORAL DISTRIBUTION</h2>
<div class="grid">
<div class="card">
{fig_l2_year.to_html(full_html=False, include_plotlyjs=False)}
</div>
<div class="card">
{fig_l2_sum.to_html(full_html=False, include_plotlyjs=False)}
</div>
</div>

<h2>FINAL (INTEGRASI LEVEL 1 + LEVEL 2)</h2>
<div class="card">
{fig_quad.to_html(full_html=False, include_plotlyjs=False)}
</div>

<div class="grid">
<div class="card">
{fig_slope.to_html(full_html=False, include_plotlyjs=False)}
</div>
<div class="card">
{fig_gap.to_html(full_html=False, include_plotlyjs=False)}
</div>
</div>

</body>
</html>
"""

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html)

print("Dashboard berhasil dibuat: index.html")
