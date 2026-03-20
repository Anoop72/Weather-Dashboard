/**
 * ClimateScope — Chart Rendering Utilities
 * Wraps Chart.js with project-specific defaults
 */

import { MONTHS, CITIES, annualAvgTemp, annualTotalRain, anomalies, cumulativeRain } from './data.js';

const CHART_DEFAULTS = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: { legend: { display: false } },
  scales: {
    x: { ticks: { color: '#7a8fa8' }, grid: { color: 'rgba(100,160,255,0.06)' } },
    y: { ticks: { color: '#7a8fa8' }, grid: { color: 'rgba(100,160,255,0.06)' } },
  },
};

/**
 * Destroy existing chart instance if present
 */
export function destroyChart(instances, id) {
  if (instances[id]) {
    instances[id].destroy();
    delete instances[id];
  }
}

/**
 * Render a multi-city temperature line chart
 */
export function renderTempLine(ctx, activeCities) {
  const vis = CITIES.filter(c => activeCities.has(c.name));
  return new Chart(ctx, {
    type: 'line',
    data: {
      labels: MONTHS,
      datasets: vis.map(c => ({
        label: c.name,
        data: c.temp,
        borderColor: c.color,
        backgroundColor: c.color + '18',
        borderWidth: 2.5,
        pointRadius: 3.5,
        pointBackgroundColor: c.color,
        fill: false,
        tension: 0.35,
      })),
    },
    options: {
      ...CHART_DEFAULTS,
      scales: {
        ...CHART_DEFAULTS.scales,
        y: { ...CHART_DEFAULTS.scales.y, title: { display: true, text: '°C', color: '#7a8fa8' } },
      },
    },
  });
}

/**
 * Render a monthly rainfall bar chart
 */
export function renderRainBar(ctx, activeCities) {
  const vis = CITIES.filter(c => activeCities.has(c.name));
  return new Chart(ctx, {
    type: 'bar',
    data: {
      labels: MONTHS,
      datasets: vis.map(c => ({
        label: c.name,
        data: c.rain,
        backgroundColor: c.color + 'bb',
        borderRadius: 3,
      })),
    },
    options: {
      ...CHART_DEFAULTS,
      scales: {
        x: { ...CHART_DEFAULTS.scales.x, grid: { display: false } },
        y: { ...CHART_DEFAULTS.scales.y, title: { display: true, text: 'mm', color: '#7a8fa8' } },
      },
    },
  });
}

/**
 * Render cumulative rainfall line chart
 */
export function renderCumRain(ctx, activeCities) {
  const vis = CITIES.filter(c => activeCities.has(c.name));
  return new Chart(ctx, {
    type: 'line',
    data: {
      labels: MONTHS,
      datasets: vis.map(c => ({
        label: c.name,
        data: cumulativeRain(c),
        borderColor: c.color,
        backgroundColor: 'transparent',
        borderWidth: 2,
        pointRadius: 0,
        tension: 0.4,
      })),
    },
    options: {
      ...CHART_DEFAULTS,
      scales: {
        x: { ...CHART_DEFAULTS.scales.x, grid: { display: false } },
        y: { ...CHART_DEFAULTS.scales.y, title: { display: true, text: 'mm', color: '#7a8fa8' } },
      },
    },
  });
}

/**
 * Render temperature anomaly bar chart
 */
export function renderAnomaly(ctx) {
  return new Chart(ctx, {
    type: 'bar',
    data: {
      labels: MONTHS,
      datasets: CITIES.map(c => ({
        label: c.name,
        data: anomalies(c),
        backgroundColor: c.color + '99',
        borderRadius: 3,
      })),
    },
    options: {
      ...CHART_DEFAULTS,
      plugins: {
        legend: {
          display: true,
          labels: { color: '#7a8fa8', font: { size: 12 }, boxWidth: 10, boxHeight: 10 },
        },
      },
      scales: {
        x: { ...CHART_DEFAULTS.scales.x, grid: { display: false } },
        y: { ...CHART_DEFAULTS.scales.y, title: { display: true, text: 'Δ°C', color: '#7a8fa8' } },
      },
    },
  });
}

/**
 * Render bubble scatter: avg temp vs total rain
 */
export function renderScatter(ctx) {
  return new Chart(ctx, {
    type: 'bubble',
    data: {
      datasets: CITIES.map(c => ({
        label: c.name,
        data: [{ x: annualAvgTemp(c), y: annualTotalRain(c), r: 10 }],
        backgroundColor: c.color + '88',
        borderColor: c.color,
        borderWidth: 1.5,
      })),
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          labels: { color: '#7a8fa8', font: { size: 12 }, boxWidth: 10, boxHeight: 10 },
        },
      },
      scales: {
        x: {
          title: { display: true, text: 'Annual Avg Temp (°C)', color: '#7a8fa8', font: { size: 11 } },
          ticks: { color: '#7a8fa8' },
          grid: { color: 'rgba(100,160,255,0.06)' },
        },
        y: {
          title: { display: true, text: 'Annual Rainfall (mm)', color: '#7a8fa8', font: { size: 11 } },
          ticks: { color: '#7a8fa8' },
          grid: { color: 'rgba(100,160,255,0.06)' },
        },
      },
    },
  });
}
