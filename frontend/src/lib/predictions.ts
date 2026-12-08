import type { CellRisk, GridCellFeature, RiskCategory, RiskSummary } from '@/types'
import type { PredictionCell, PredictionTarget } from '@/lib/api'
import { GRID_CELLS } from '@/data/indore-grid'

const GRID_BY_ID = new Map<string, GridCellFeature>(GRID_CELLS.map((cell) => [cell.id, cell]))

export const PREDICTION_TARGET_META: Record<
  PredictionTarget,
  { label: string; short: string; description: string; category: RiskCategory }
> = {
  waterlogging: {
    label: 'Waterlogging',
    short: 'Waterlogging',
    description: 'Where standing water is most likely to be reported.',
    category: 'waterlogging',
  },
  road_damage: {
    label: 'Road damage',
    short: 'Road',
    description: 'Where potholes and pavement damage are most likely.',
    category: 'road_deterioration',
  },
  contamination: {
    label: 'Water contamination',
    short: 'Contamination',
    description: 'Weak-proxy exposure screen — not a water-quality test.',
    category: 'waterlogging',
  },
}

/** Convert API prediction cells into the CellRisk shape used by the map. */
export function predictionCellsToRisks(
  cells: PredictionCell[],
  target: PredictionTarget,
): CellRisk[] {
  const category = PREDICTION_TARGET_META[target].category
  return cells
    .map((item) => {
      const grid = GRID_BY_ID.get(item.cellId)
      if (!grid) return null
      return {
        cell: grid,
        probability: item.probability,
        level: item.level,
        category,
        factors: item.factors,
        uncertainty: item.uncertainty,
        dataCompleteness: item.dataCompleteness,
      } satisfies CellRisk
    })
    .filter((item): item is CellRisk => item !== null)
}

export function predictionSummaryToRiskSummary(summary: {
  meanProbability: number
  counts: Record<'low' | 'moderate' | 'high' | 'critical', number>
  criticalCells: number
  highCells: number
  totalCells: number
}): RiskSummary {
  return {
    meanProbability: summary.meanProbability,
    counts: summary.counts,
    criticalCells: summary.criticalCells,
    highCells: summary.highCells,
    totalCells: summary.totalCells,
  }
}
