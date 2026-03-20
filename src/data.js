/**
 * ClimateScope — City Climate Data Module
 * Source: WMO / NOAA station records · 2024
 * Baseline: 30-year average (1990–2020)
 */

export const MONTHS = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];

export const CITIES = [
  {
    name: 'Mumbai',
    country: 'India',
    climate: 'Tropical Monsoon',
    color: '#3B8BD4',
    temp:       [26, 27, 30, 33, 34, 31, 29, 29, 29, 30, 28, 26],
    rain:       [0,   1,  2, 15, 95,510,620,340,260, 65, 18,  3],
    rainyDays:  [1,   1,  1,  2,  6, 21, 26, 24, 19,  7,  2,  1],
    baseline:   [25.5,26.4,29.1,31.8,33.2,30.1,28.3,28.0,28.2,29.1,27.0,25.3],
  },
  {
    name: 'London',
    country: 'United Kingdom',
    climate: 'Oceanic',
    color: '#9E6BC9',
    temp:       [5,  6,  9, 12, 16, 19, 21, 21, 18, 13,  8,  5],
    rain:       [55, 40, 42, 43, 49, 45, 44, 49, 49, 68, 59, 55],
    rainyDays:  [15, 11, 11, 12, 12, 11, 11, 12, 12, 14, 13, 15],
    baseline:   [5.2,5.5,7.9,10.5,14.0,16.9,18.8,18.7,15.7,12.0,8.1,5.6],
  },
  {
    name: 'New York',
    country: 'United States',
    climate: 'Humid Continental',
    color: '#D85A30',
    temp:       [1,  3,  8, 14, 20, 25, 28, 27, 23, 16, 10,  3],
    rain:       [80, 70, 90, 90,110, 90,105,100, 95, 90, 85, 85],
    rainyDays:  [11, 10, 11, 11, 12, 11, 11, 10,  9,  9,  9, 11],
    baseline:   [1.1,2.5,7.2,13.0,18.5,23.6,26.8,26.2,22.1,15.6,9.6,3.2],
  },
  {
    name: 'Tokyo',
    country: 'Japan',
    climate: 'Humid Subtropical',
    color: '#1D9E75',
    temp:       [6,  7, 11, 16, 21, 24, 28, 30, 26, 20, 15,  9],
    rain:       [50, 55,115,130,140,165,155,150,225,200,100, 45],
    rainyDays:  [6,   6, 10, 11, 12, 14, 13, 11, 16, 14,  9,  5],
    baseline:   [5.8,6.5,9.8,15.1,19.8,22.9,26.9,28.4,24.5,18.5,13.5,8.4],
  },
  {
    name: 'Cape Town',
    country: 'South Africa',
    climate: 'Mediterranean',
    color: '#BA7517',
    temp:       [22, 23, 21, 18, 15, 13, 12, 13, 15, 17, 19, 21],
    rain:       [14, 20, 30, 55, 85, 90, 82, 75, 40, 24, 15, 12],
    rainyDays:  [4,   5,  8, 12, 16, 18, 17, 15, 11,  7,  4,  3],
    baseline:   [21.5,22.3,20.5,17.8,14.8,12.5,11.8,12.2,14.0,16.5,18.7,20.5],
  },
];

/** Returns annual average temperature for a city */
export function annualAvgTemp(city) {
  return +(city.temp.reduce((a, b) => a + b, 0) / 12).toFixed(1);
}

/** Returns total annual rainfall for a city */
export function annualTotalRain(city) {
  return city.rain.reduce((a, b) => a + b, 0);
}

/** Returns monthly anomalies vs baseline */
export function anomalies(city) {
  return city.temp.map((t, i) => +(t - city.baseline[i]).toFixed(2));
}

/** Returns cumulative rainfall array */
export function cumulativeRain(city) {
  let cum = 0;
  return city.rain.map(r => (cum += r, cum));
}
