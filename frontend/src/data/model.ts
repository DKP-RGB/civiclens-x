import type { ModelInfo } from '@/types'

export const MODEL_INFO: ModelInfo = {
  name: 'CivicLens incident-trained logistic models',
  version: '0.3.0',
  algorithm: 'L2 logistic regression (IRLS) · calibrated · waterlogging, road damage and contamination heads',
  status: 'Trained on simulated incident labels; not validated on verified Indore outcomes',
  horizonHours: 24,
  trainedAt: '2026-12-08',
  metrics: {
    precision: 0.25,
    recall: 0.4,
    f1: 0.3077,
    prAuc: 0.1893,
  },
  dataSources: [
    {
      label: 'Indore City boundary',
      provenance: 'public_dataset',
      note: 'OpenStreetMap relation 16636427, ODbL 1.0. Not an official municipal notification boundary.',
    },
    {
      label: 'Elevation & slope',
      provenance: 'public_dataset',
      note: 'Copernicus DEM GLO-90 sampled through the free Open-Meteo Elevation API; slope derived at 250 m.',
    },
    {
      label: 'Road density & drainage proximity',
      provenance: 'public_dataset',
      note: 'OpenStreetMap major roads and mapped waterways. Municipal stormwater drain records are not available.',
    },
    {
      label: 'Training labels',
      provenance: 'simulated',
      note: '316 synthetic incidents mapped to 250 m cells: waterlogging/drainage, pothole/road damage, and water-contact (drainage/garbage/waterlogging) labels. Not real complaints.',
    },
    {
      label: 'Locality susceptibility prior',
      provenance: 'simulated',
      note: 'Simulated locality baseline used by the demo incident generator and as one model feature.',
    },
    {
      label: 'Impervious-surface proxy',
      provenance: 'simulated',
      note: 'Bundled built-up proxy used as a model feature. The OSM land-use layer is available but not yet wired into the trained head.',
    },
    {
      label: 'Water-quality samples',
      provenance: 'simulated',
      note: 'None exist. The contamination head is a weak proxy exposure screen, not a laboratory measurement.',
    },
    {
      label: 'Rainfall observations & forecast',
      provenance: 'public_dataset',
      note: 'Open-Meteo ERA5 archive and 7-day forecast for Indore, ingested by the backend. Live rainfall is not yet a model input.',
    },
  ],
  disclaimer:
    'Trained models, simulated labels. The reported metrics describe a seeded 70/15/15 split of simulated incidents, not real Indore outcomes. Probabilities are calibrated to the simulated prevalence; risk levels are relative bands within the 1,887 cells. The contamination head is a weak proxy screen. Do not use for operational warnings.',
}

export const MODEL_METRIC_ROWS = [
  { key: 'precision', label: 'Precision' },
  { key: 'recall', label: 'Recall' },
  { key: 'f1', label: 'F1 score' },
  { key: 'prAuc', label: 'PR-AUC' },
] as const
