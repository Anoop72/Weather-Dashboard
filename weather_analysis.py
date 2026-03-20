"""
╔══════════════════════════════════════════════════════════════╗
║        ClimateScope — Weather Data Analysis Script           ║
║        Python · pandas · matplotlib · seaborn               ║
╚══════════════════════════════════════════════════════════════╝

Usage:
    python weather_analysis.py

Requirements:
    pip install pandas matplotlib seaborn numpy

Outputs:
    - weather_data.csv              (full dataset)
    - anomalies.csv                 (anomaly table)
    - city_summary.csv              (annual summary stats)
    - plots/temperature_trends.png
    - plots/rainfall_patterns.png
    - plots/temperature_anomalies.png
    - plots/city_comparison.png
    - plots/correlation_heatmap.png
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch
import warnings
warnings.filterwarnings('ignore')

# ─────────────────────────────────────────
# 0. SETUP
# ─────────────────────────────────────────
os.makedirs('plots', exist_ok=True)

MONTHS = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']

CITIES = {
    'Mumbai': {
        'color': '#3B8BD4',
        'temp':       [26, 27, 30, 33, 34, 31, 29, 29, 29, 30, 28, 26],
        'rain':       [0,   1,  2, 15, 95,510,620,340,260, 65, 18,  3],
        'rainy_days': [1,   1,  1,  2,  6, 21, 26, 24, 19,  7,  2,  1],
        'baseline':   [25.5,26.4,29.1,31.8,33.2,30.1,28.3,28.0,28.2,29.1,27.0,25.3],
    },
    'London': {
        'color': '#9E6BC9',
        'temp':       [5,  6,  9, 12, 16, 19, 21, 21, 18, 13,  8,  5],
        'rain':       [55, 40, 42, 43, 49, 45, 44, 49, 49, 68, 59, 55],
        'rainy_days': [15, 11, 11, 12, 12, 11, 11, 12, 12, 14, 13, 15],
        'baseline':   [5.2,5.5,7.9,10.5,14.0,16.9,18.8,18.7,15.7,12.0,8.1,5.6],
    },
    'New York': {
        'color': '#D85A30',
        'temp':       [1,  3,  8, 14, 20, 25, 28, 27, 23, 16, 10,  3],
        'rain':       [80, 70, 90, 90,110, 90,105,100, 95, 90, 85, 85],
        'rainy_days': [11, 10, 11, 11, 12, 11, 11, 10,  9,  9,  9, 11],
        'baseline':   [1.1,2.5,7.2,13.0,18.5,23.6,26.8,26.2,22.1,15.6,9.6,3.2],
    },
    'Tokyo': {
        'color': '#1D9E75',
        'temp':       [6,  7, 11, 16, 21, 24, 28, 30, 26, 20, 15,  9],
        'rain':       [50, 55,115,130,140,165,155,150,225,200,100, 45],
        'rainy_days': [6,   6, 10, 11, 12, 14, 13, 11, 16, 14,  9,  5],
        'baseline':   [5.8,6.5,9.8,15.1,19.8,22.9,26.9,28.4,24.5,18.5,13.5,8.4],
    },
    'Cape Town': {
        'color': '#BA7517',
        'temp':       [22, 23, 21, 18, 15, 13, 12, 13, 15, 17, 19, 21],
        'rain':       [14, 20, 30, 55, 85, 90, 82, 75, 40, 24, 15, 12],
        'rainy_days': [4,   5,  8, 12, 16, 18, 17, 15, 11,  7,  4,  3],
        'baseline':   [21.5,22.3,20.5,17.8,14.8,12.5,11.8,12.2,14.0,16.5,18.7,20.5],
    },
}

# ─────────────────────────────────────────
# 1. BUILD DATAFRAMES
# ─────────────────────────────────────────
def build_dataframes():
    rows_temp, rows_rain, rows_rainy, rows_anom = [], [], [], []

    for city, data in CITIES.items():
        row_t = {'City': city}
        row_r = {'City': city}
        row_d = {'City': city}
        row_a = {'City': city}
        for i, m in enumerate(MONTHS):
            row_t[m] = data['temp'][i]
            row_r[m] = data['rain'][i]
            row_d[m] = data['rainy_days'][i]
            row_a[m] = round(data['temp'][i] - data['baseline'][i], 2)
        rows_temp.append(row_t)
        rows_rain.append(row_r)
        rows_rainy.append(row_d)
        rows_anom.append(row_a)

    df_temp  = pd.DataFrame(rows_temp).set_index('City')
    df_rain  = pd.DataFrame(rows_rain).set_index('City')
    df_rainy = pd.DataFrame(rows_rainy).set_index('City')
    df_anom  = pd.DataFrame(rows_anom).set_index('City')

    return df_temp, df_rain, df_rainy, df_anom


def build_summary(df_temp, df_rain, df_rainy):
    summary = pd.DataFrame({
        'Annual Avg Temp (°C)': df_temp.mean(axis=1).round(1),
        'Max Monthly Temp (°C)': df_temp.max(axis=1),
        'Min Monthly Temp (°C)': df_temp.min(axis=1),
        'Temp Range (°C)': (df_temp.max(axis=1) - df_temp.min(axis=1)),
        'Annual Rainfall (mm)': df_rain.sum(axis=1),
        'Max Monthly Rain (mm)': df_rain.max(axis=1),
        'Annual Rainy Days': df_rainy.sum(axis=1),
        'Climate Type': ['Tropical', 'Oceanic', 'Continental', 'Humid Subtropical', 'Mediterranean']
    })
    return summary.sort_values('Annual Avg Temp (°C)', ascending=False)


# ─────────────────────────────────────────
# 2. PLOT STYLE
# ─────────────────────────────────────────
DARK_BG  = '#0a0e14'
CARD_BG  = '#111720'
BORDER   = '#1a2232'
TEXT_COL = '#e8edf5'
MUTED    = '#7a8fa8'

def apply_dark_style(ax, title='', xlabel='', ylabel=''):
    ax.set_facecolor(CARD_BG)
    ax.figure.set_facecolor(DARK_BG)
    for spine in ax.spines.values():
        spine.set_edgecolor(BORDER)
        spine.set_linewidth(0.5)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.xaxis.label.set_color(MUTED)
    ax.yaxis.label.set_color(MUTED)
    ax.grid(True, color=BORDER, linewidth=0.5, alpha=0.6)
    ax.set_axisbelow(True)
    if title:
        ax.set_title(title, color=TEXT_COL, fontsize=11, fontweight='normal', pad=12)
    if xlabel: ax.set_xlabel(xlabel, fontsize=9, color=MUTED)
    if ylabel: ax.set_ylabel(ylabel, fontsize=9, color=MUTED)


# ─────────────────────────────────────────
# 3. PLOT: TEMPERATURE TRENDS
# ─────────────────────────────────────────
def plot_temperature(df_temp):
    fig = plt.figure(figsize=(16, 10), facecolor=DARK_BG)
    fig.suptitle('Temperature Analysis — 2024', color=TEXT_COL, fontsize=16, y=0.98)

    gs = gridspec.GridSpec(2, 2, figure=fig, hspace=0.4, wspace=0.3)
    ax1 = fig.add_subplot(gs[0, :])   # full-width line chart
    ax2 = fig.add_subplot(gs[1, 0])   # bar chart avg
    ax3 = fig.add_subplot(gs[1, 1])   # heatmap-style

    # --- Line chart ---
    for city, data in CITIES.items():
        ax1.plot(MONTHS, data['temp'], marker='o', markersize=4,
                 linewidth=2.5, color=data['color'], label=city)
        ax1.fill_between(MONTHS, data['temp'], alpha=0.08, color=data['color'])
    apply_dark_style(ax1, 'Monthly Average Temperature (°C)', '', '°C')
    ax1.legend(facecolor=CARD_BG, edgecolor=BORDER, labelcolor=TEXT_COL, fontsize=9,
               framealpha=1, ncol=5, loc='upper right')

    # --- Avg bar ---
    city_names = list(CITIES.keys())
    avgs = [np.mean(CITIES[c]['temp']) for c in city_names]
    colors = [CITIES[c]['color'] for c in city_names]
    bars = ax2.barh(city_names, avgs, color=[c+'cc' for c in colors], height=0.55)
    for bar, val in zip(bars, avgs):
        ax2.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2,
                 f'{val:.1f}°C', va='center', ha='left', color=MUTED, fontsize=9)
    apply_dark_style(ax2, 'Annual Average Temperature', '°C', '')

    # --- Heatmap (month × city) ---
    temp_matrix = np.array([CITIES[c]['temp'] for c in city_names])
    im = ax3.imshow(temp_matrix, aspect='auto', cmap='RdYlBu_r', interpolation='nearest')
    ax3.set_xticks(range(12))
    ax3.set_xticklabels([m[:1] for m in MONTHS], color=MUTED, fontsize=8)
    ax3.set_yticks(range(len(city_names)))
    ax3.set_yticklabels(city_names, color=TEXT_COL, fontsize=9)
    ax3.set_title('Temperature Heatmap (°C)', color=TEXT_COL, fontsize=11, pad=12)
    ax3.set_facecolor(CARD_BG)
    cbar = plt.colorbar(im, ax=ax3, shrink=0.8)
    cbar.ax.tick_params(colors=MUTED, labelsize=8)
    for spine in ax3.spines.values():
        spine.set_edgecolor(BORDER)
    # Add values inside cells
    for i in range(len(city_names)):
        for j in range(12):
            ax3.text(j, i, str(temp_matrix[i,j]), ha='center', va='center',
                     fontsize=7, color='white' if temp_matrix[i,j] > 20 else 'black')

    plt.savefig('plots/temperature_trends.png', dpi=150, bbox_inches='tight',
                facecolor=DARK_BG, edgecolor='none')
    plt.close()
    print("  ✓  plots/temperature_trends.png")


# ─────────────────────────────────────────
# 4. PLOT: RAINFALL PATTERNS
# ─────────────────────────────────────────
def plot_rainfall(df_rain):
    fig = plt.figure(figsize=(16, 10), facecolor=DARK_BG)
    fig.suptitle('Rainfall Analysis — 2024', color=TEXT_COL, fontsize=16, y=0.98)

    gs = gridspec.GridSpec(2, 3, figure=fig, hspace=0.45, wspace=0.35)
    ax1 = fig.add_subplot(gs[0, :])      # full-width bars
    ax2 = fig.add_subplot(gs[1, 0:2])    # cumulative
    ax3 = fig.add_subplot(gs[1, 2])      # rainy days

    x = np.arange(12)
    n = len(CITIES)
    w = 0.15
    offsets = np.linspace(-(n-1)/2*w, (n-1)/2*w, n)

    for i, (city, data) in enumerate(CITIES.items()):
        ax1.bar(x + offsets[i], data['rain'], width=w, color=data['color']+'cc',
                label=city, edgecolor='none')
    ax1.set_xticks(x)
    ax1.set_xticklabels(MONTHS)
    apply_dark_style(ax1, 'Monthly Rainfall (mm)', '', 'mm')
    ax1.legend(facecolor=CARD_BG, edgecolor=BORDER, labelcolor=TEXT_COL, fontsize=9,
               framealpha=1, ncol=5)

    # --- Cumulative ---
    for city, data in CITIES.items():
        cum = np.cumsum(data['rain'])
        ax2.plot(MONTHS, cum, linewidth=2.5, color=data['color'], label=city)
        ax2.fill_between(MONTHS, cum, alpha=0.06, color=data['color'])
    apply_dark_style(ax2, 'Cumulative Annual Rainfall', '', 'mm')
    ax2.legend(facecolor=CARD_BG, edgecolor=BORDER, labelcolor=TEXT_COL, fontsize=8, framealpha=1)

    # --- Rainy days polar/donut-like bar ---
    for city, data in CITIES.items():
        ax3.plot(MONTHS, data['rainy_days'], marker='s', markersize=3,
                 linewidth=1.5, color=data['color'], alpha=0.8)
    apply_dark_style(ax3, 'Rainy Days per Month', '', 'days')

    plt.savefig('plots/rainfall_patterns.png', dpi=150, bbox_inches='tight',
                facecolor=DARK_BG, edgecolor='none')
    plt.close()
    print("  ✓  plots/rainfall_patterns.png")


# ─────────────────────────────────────────
# 5. PLOT: ANOMALIES
# ─────────────────────────────────────────
def plot_anomalies(df_anom):
    fig, axes = plt.subplots(1, 2, figsize=(16, 6), facecolor=DARK_BG)
    fig.suptitle('Temperature Anomalies vs 30-Year Baseline', color=TEXT_COL, fontsize=16, y=1.02)

    # --- Grouped bar chart ---
    ax = axes[0]
    x = np.arange(12)
    n = len(CITIES)
    w = 0.15
    offsets = np.linspace(-(n-1)/2*w, (n-1)/2*w, n)
    for i, (city, data) in enumerate(CITIES.items()):
        anomalies = [round(data['temp'][j] - data['baseline'][j], 2) for j in range(12)]
        ax.bar(x + offsets[i], anomalies, width=w, color=data['color']+'cc', label=city)
    ax.axhline(0, color=MUTED, linewidth=0.8, linestyle='--', alpha=0.6)
    ax.set_xticks(x)
    ax.set_xticklabels(MONTHS)
    apply_dark_style(ax, 'Monthly Anomaly per City (Δ°C)', '', 'Δ°C')
    ax.legend(facecolor=CARD_BG, edgecolor=BORDER, labelcolor=TEXT_COL, fontsize=8, framealpha=1)

    # --- Annual mean anomaly ---
    ax2 = axes[1]
    city_names = list(CITIES.keys())
    mean_anom = df_anom.mean(axis=1).values
    colors_list = [CITIES[c]['color'] for c in city_names]
    bars = ax2.bar(city_names, mean_anom, color=[c+'cc' for c in colors_list], width=0.55, edgecolor='none')
    for bar, val in zip(bars, mean_anom):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.03,
                 f'{val:+.2f}°', ha='center', va='bottom', color=MUTED, fontsize=9)
    ax2.axhline(0, color=MUTED, linewidth=0.8, linestyle='--', alpha=0.6)
    apply_dark_style(ax2, 'Annual Mean Anomaly (Δ°C)', '', 'Δ°C')

    plt.tight_layout()
    plt.savefig('plots/temperature_anomalies.png', dpi=150, bbox_inches='tight',
                facecolor=DARK_BG, edgecolor='none')
    plt.close()
    print("  ✓  plots/temperature_anomalies.png")


# ─────────────────────────────────────────
# 6. PLOT: CITY COMPARISON (SCATTER)
# ─────────────────────────────────────────
def plot_comparison():
    fig, axes = plt.subplots(1, 2, figsize=(14, 6), facecolor=DARK_BG)
    fig.suptitle('City Climate Comparison', color=TEXT_COL, fontsize=16, y=1.02)

    # --- Scatter: avg temp vs total rain ---
    ax = axes[0]
    for city, data in CITIES.items():
        avg_t = np.mean(data['temp'])
        tot_r = sum(data['rain'])
        ax.scatter(avg_t, tot_r, color=data['color'], s=180, zorder=5, edgecolors='white',
                   linewidths=0.5, label=city)
        ax.annotate(city, (avg_t, tot_r), textcoords='offset points', xytext=(8, 4),
                    fontsize=8, color=data['color'])
    apply_dark_style(ax, 'Avg Temp vs Annual Rainfall', 'Annual Avg Temp (°C)', 'Annual Rainfall (mm)')

    # --- Radar-like: normalized metrics ---
    ax2 = axes[1]
    metrics = ['Avg Temp', 'Peak Rain', 'Rainy Days', 'Temp Range']
    city_names = list(CITIES.keys())
    data_norm = []
    raw = {
        'Avg Temp':   [np.mean(CITIES[c]['temp']) for c in city_names],
        'Peak Rain':  [max(CITIES[c]['rain']) for c in city_names],
        'Rainy Days': [sum(CITIES[c]['rainy_days']) for c in city_names],
        'Temp Range': [max(CITIES[c]['temp'])-min(CITIES[c]['temp']) for c in city_names],
    }
    norm = {k: [(v - min(vals)) / (max(vals) - min(vals) + 1e-9) for v in vals]
            for k, vals in raw.items()}

    x = np.arange(len(metrics))
    w = 0.15
    offsets = np.linspace(-(len(city_names)-1)/2*w, (len(city_names)-1)/2*w, len(city_names))
    for i, city in enumerate(city_names):
        vals = [norm[m][i] for m in metrics]
        ax2.bar(x + offsets[i], vals, width=w, color=CITIES[city]['color']+'cc', label=city)
    ax2.set_xticks(x)
    ax2.set_xticklabels(metrics, fontsize=9)
    apply_dark_style(ax2, 'Normalized Climate Metrics', '', 'Normalized Score (0–1)')
    ax2.legend(facecolor=CARD_BG, edgecolor=BORDER, labelcolor=TEXT_COL, fontsize=8, framealpha=1)

    plt.tight_layout()
    plt.savefig('plots/city_comparison.png', dpi=150, bbox_inches='tight',
                facecolor=DARK_BG, edgecolor='none')
    plt.close()
    print("  ✓  plots/city_comparison.png")


# ─────────────────────────────────────────
# 7. PLOT: CORRELATION HEATMAP
# ─────────────────────────────────────────
def plot_correlation(df_temp, df_rain):
    # Build a flat dataframe for correlation
    records = []
    for city, data in CITIES.items():
        for i, m in enumerate(MONTHS):
            records.append({
                'month_num': i + 1,
                'temp': data['temp'][i],
                'rain': data['rain'][i],
                'rainy_days': data['rainy_days'][i],
                'anomaly': round(data['temp'][i] - data['baseline'][i], 2),
            })
    df_all = pd.DataFrame(records)
    corr = df_all.corr()

    fig, axes = plt.subplots(1, 2, figsize=(14, 5), facecolor=DARK_BG)
    fig.suptitle('Statistical Correlation Analysis', color=TEXT_COL, fontsize=16, y=1.02)

    # --- Correlation matrix ---
    ax = axes[0]
    im = ax.imshow(corr.values, cmap='RdBu', vmin=-1, vmax=1, aspect='auto')
    ax.set_xticks(range(len(corr.columns)))
    ax.set_yticks(range(len(corr.columns)))
    ax.set_xticklabels(corr.columns, color=TEXT_COL, fontsize=9, rotation=30, ha='right')
    ax.set_yticklabels(corr.columns, color=TEXT_COL, fontsize=9)
    ax.set_facecolor(CARD_BG)
    for spine in ax.spines.values(): spine.set_edgecolor(BORDER)
    for i in range(len(corr)):
        for j in range(len(corr.columns)):
            ax.text(j, i, f'{corr.values[i,j]:.2f}', ha='center', va='center',
                    fontsize=9, color='white' if abs(corr.values[i,j]) > 0.4 else MUTED)
    plt.colorbar(im, ax=ax, shrink=0.8).ax.tick_params(colors=MUTED, labelsize=8)
    ax.set_title('Correlation Matrix', color=TEXT_COL, fontsize=11, pad=12)

    # --- Scatter: temp vs rain by month ---
    ax2 = axes[1]
    scatter_colors = plt.cm.plasma(np.linspace(0.15, 0.9, 12))
    for i, (city, data) in enumerate(CITIES.items()):
        ax2.scatter(data['temp'], data['rain'], c=[CITIES[city]['color']]*12,
                    s=50, alpha=0.7, label=city, edgecolors='none')
    z = np.polyfit(df_all['temp'], df_all['rain'], 1)
    p = np.poly1d(z)
    xs = np.linspace(df_all['temp'].min(), df_all['temp'].max(), 100)
    ax2.plot(xs, p(xs), '--', color=MUTED, linewidth=1.2, alpha=0.7, label='Trend')
    apply_dark_style(ax2, 'Temperature vs Rainfall', 'Temperature (°C)', 'Rainfall (mm)')
    ax2.legend(facecolor=CARD_BG, edgecolor=BORDER, labelcolor=TEXT_COL, fontsize=8, framealpha=1)

    plt.tight_layout()
    plt.savefig('plots/correlation_heatmap.png', dpi=150, bbox_inches='tight',
                facecolor=DARK_BG, edgecolor='none')
    plt.close()
    print("  ✓  plots/correlation_heatmap.png")


# ─────────────────────────────────────────
# 8. EXPORT CSVs
# ─────────────────────────────────────────
def export_csvs(df_temp, df_rain, df_rainy, df_anom, summary):
    # Full dataset (long format)
    records = []
    for city, data in CITIES.items():
        for i, m in enumerate(MONTHS):
            records.append({
                'city': city,
                'month': m,
                'month_num': i + 1,
                'temp_c': data['temp'][i],
                'rainfall_mm': data['rain'][i],
                'rainy_days': data['rainy_days'][i],
                'baseline_c': data['baseline'][i],
                'temp_anomaly_c': round(data['temp'][i] - data['baseline'][i], 2),
            })
    df_full = pd.DataFrame(records)
    df_full.to_csv('weather_data.csv', index=False)
    print("  ✓  weather_data.csv")

    df_anom.to_csv('anomalies.csv')
    print("  ✓  anomalies.csv")

    summary.to_csv('city_summary.csv')
    print("  ✓  city_summary.csv")

    return df_full


# ─────────────────────────────────────────
# 9. ANALYSIS REPORT
# ─────────────────────────────────────────
def print_report(summary, df_full):
    SEP = '─' * 60
    print(f'\n{SEP}')
    print(' CLIMATESCOPE · WEATHER DATA ANALYSIS REPORT · 2024')
    print(SEP)

    print('\n📊  CITY SUMMARY\n')
    print(summary.to_string())

    print(f'\n{SEP}')
    print('\n🌡️   TEMPERATURE INSIGHTS\n')
    hottest_city = summary['Annual Avg Temp (°C)'].idxmax()
    coolest_city = summary['Annual Avg Temp (°C)'].idxmin()
    print(f'  Hottest city  : {hottest_city} ({summary.loc[hottest_city,"Annual Avg Temp (°C)"]}°C avg)')
    print(f'  Coolest city  : {coolest_city} ({summary.loc[coolest_city,"Annual Avg Temp (°C)"]}°C avg)')
    print(f'  Widest range  : {summary["Temp Range (°C)"].idxmax()} ({summary["Temp Range (°C)"].max()}°C spread)')

    print(f'\n{SEP}')
    print('\n🌧️   RAINFALL INSIGHTS\n')
    wettest = summary['Annual Rainfall (mm)'].idxmax()
    driest  = summary['Annual Rainfall (mm)'].idxmin()
    print(f'  Wettest city  : {wettest} ({summary.loc[wettest,"Annual Rainfall (mm)"]}mm/yr)')
    print(f'  Driest city   : {driest} ({summary.loc[driest,"Annual Rainfall (mm)"]}mm/yr)')
    peak = df_full.loc[df_full['rainfall_mm'].idxmax()]
    print(f'  Peak month    : {peak["city"]} — {peak["month"]} ({peak["rainfall_mm"]}mm)')

    print(f'\n{SEP}')
    print('\n⚠️   ANOMALY HIGHLIGHTS\n')
    top_anom = df_full.nlargest(5, 'temp_anomaly_c')[['city','month','temp_c','baseline_c','temp_anomaly_c']]
    print(top_anom.to_string(index=False))

    print(f'\n{SEP}')
    print('\n📂  EXPORTED FILES\n')
    print('  weather_data.csv     — full monthly dataset (long format)')
    print('  anomalies.csv        — temperature anomaly table')
    print('  city_summary.csv     — annual summary statistics')
    print('  plots/               — 5 analysis charts (PNG, 150 dpi)')
    print(f'\n{SEP}\n')


# ─────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────
if __name__ == '__main__':
    print('\n🌍  ClimateScope Weather Analysis')
    print('    Running data pipeline...\n')

    print('  → Building dataframes...')
    df_temp, df_rain, df_rainy, df_anom = build_dataframes()
    summary = build_summary(df_temp, df_rain, df_rainy)

    print('  → Generating plots...')
    plot_temperature(df_temp)
    plot_rainfall(df_rain)
    plot_anomalies(df_anom)
    plot_comparison()
    plot_correlation(df_temp, df_rain)

    print('\n  → Exporting CSV files...')
    df_full = export_csvs(df_temp, df_rain, df_rainy, df_anom, summary)

    print_report(summary, df_full)
