import * as React from 'react'
import {
  AlertTriangle,
  BrainCircuit,
  Construction,
  Droplets,
  Info,
  Layers,
  MapPinned,
  RefreshCw,
  Sparkles,
  Waves,
} from 'lucide-react'
import type { GridCellFeature } from '@/types'
import { PageHeader } from '@/components/layout/page-header'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Select } from '@/components/ui/input'
import { Switch } from '@/components/ui/switch'
import { Sheet, SheetBody } from '@/components/ui/dialog'
import { InlineNote, ProvenanceBadge, RiskBadge } from '@/components/domain/badges'
import { FactorBars } from '@/components/domain/factor-bars'
import { RiskDistribution } from '@/components/domain/risk-distribution'
import { RiskGauge } from '@/components/domain/risk-gauge'
import { IndoreMap } from '@/components/map/IndoreMap'
import { INCIDENTS } from '@/data/incidents'
import { LOCALITIES } from '@/data/localities'
import { GRID_CELLS } from '@/data/indore-grid'
import {
  fetchExplanation,
  type ExplanationResponse,
  type PredictionCell,
  type PredictionTarget,
} from '@/lib/api'
import { usePredictionSurface } from '@/lib/use-prediction-surface'
import { PREDICTION_TARGET_META, predictionCellsToRisks } from '@/lib/predictions'
import { cn, formatNumber, pct } from '@/lib/utils'

const GRID_BY_ID = new Map<string, GridCellFeature>(GRID_CELLS.map((cell) => [cell.id, cell]))

const TARGETS: Array<{ value: PredictionTarget; label: string }> = [
  { value: 'waterlogging', label: 'Waterlogging' },
  { value: 'road_damage', label: 'Road damage' },
  { value: 'contamination', label: 'Water contamination' },
]

const TARGET_ICON = {
  waterlogging: Waves,
  road_damage: Construction,
  contamination: Droplets,
} as const

export function FutureRiskMap() {
  const [target, setTarget] = React.useState<PredictionTarget>('waterlogging')
  const [selectedId, setSelectedId] = React.useState<string | null>(null)
  const [layers, setLayers] = React.useState({
    grid: true,
    heatmap: true,
    incidents: false,
    labels: true,
    roads: true,
    waterlines: true,
  })
  const surface = usePredictionSurface(target)
  const data = surface.data
  const TargetIcon = TARGET_ICON[target]

  const risks = React.useMemo(
    () => (data ? predictionCellsToRisks(data.cells, target) : []),
    [data, target],
  )
  const selected = React.useMemo(
    () => data?.cells.find((cell) => cell.cellId === selectedId) ?? null,
    [data, selectedId],
  )

  const [explanation, setExplanation] = React.useState<ExplanationResponse | null>(null)
  const [explainStatus, setExplainStatus] = React.useState<'idle' | 'loading' | 'ready' | 'error'>('idle')
  const [explainError, setExplainError] = React.useState<string | null>(null)

  React.useEffect(() => {
    setExplanation(null)
    setExplainError(null)
    if (!selected) {
      setExplainStatus('idle')
      return
    }
    const controller = new AbortController()
    setExplainStatus('loading')
    fetchExplanation(selected.cellId, target, controller.signal)
      .then((result) => {
        setExplanation(result)
        setExplainStatus('ready')
      })
      .catch((error: unknown) => {
        if (controller.signal.aborted) return
        setExplainError(error instanceof Error ? error.message : 'The explanation service did not answer.')
        setExplainStatus('error')
      })
    return () => controller.abort()
  }, [selected, target])

  const summary = data?.summary
  const testMetrics = data?.metrics.test

  function resetView() {
    setTarget('waterlogging')
    setSelectedId(null)
    setLayers({ grid: true, heatmap: true, incidents: false, labels: true, roads: true, waterlines: true })
  }

  return (
    <>
      <PageHeader
        eyebrow={
          <>
            <span className="flex items-center gap-1.5">
              <MapPinned className="h-3 w-3 text-primary" />
              Prediction map
            </span>
            <ProvenanceBadge kind="model_output" label="Trained models" />
            <ProvenanceBadge kind="simulated" label="Training labels" />
          </>
        }
        title="Three prediction surfaces for Indore"
        description="Road damage, waterlogging and water-contact contamination exposure on one 250 m grid. Toggle roads and waterlines, tap a cell, and read a grounded explanation."
        actions={
          <>
            <Select
              value={target}
              onChange={(event) => {
                setTarget(event.target.value as PredictionTarget)
                setSelectedId(null)
              }}
              aria-label="Prediction target"
              className="w-[220px]"
            >
              {TARGETS.map((item) => (
                <option key={item.value} value={item.value}>
                  {item.label}
                </option>
              ))}
            </Select>
            <Button variant="outline" size="sm" className="gap-1.5" onClick={surface.reload}>
              <RefreshCw className={cn('h-3.5 w-3.5', surface.status === 'loading' && 'animate-spin')} />
              Refresh
            </Button>
          </>
        }
      />

      {surface.status === 'offline' ? (
        <InlineNote tone="warning" className="mb-4">
          <AlertTriangle className="mt-0.5 h-3 w-3 shrink-0" />
          <span>
            The prediction API is offline ({surface.error ?? 'no response'}). Start the FastAPI backend with
            <code className="mx-1 rounded bg-background/60 px-1">uvicorn app.main:app --reload</code>
            from <code className="rounded bg-background/60 px-1">backend</code>.
          </span>
        </InlineNote>
      ) : null}

      <div className="mb-4 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard
          label="Mean score"
          value={summary ? pct(summary.meanProbability) : '—'}
          hint={PREDICTION_TARGET_META[target].description}
        />
        <MetricCard
          label="High / critical"
          value={summary ? formatNumber(summary.highCells + summary.criticalCells) : '—'}
          hint={summary ? `${formatNumber(summary.totalCells)} cells scored` : 'Waiting for the model'}
        />
        <MetricCard
          label="Training positives"
          value={summary ? formatNumber(summary.trainingPositives) : '—'}
          hint="Cells with a recorded simulated incident label"
        />
        <MetricCard
          label="Test ROC-AUC"
          value={testMetrics ? testMetrics.rocAuc.toFixed(3) : '—'}
          hint="Held-out split of simulated labels only"
        />
      </div>

      <div className="grid gap-4 xl:grid-cols-[1fr_340px] xl:items-start">
        <Card>
          <CardHeader className="flex-row items-start justify-between gap-3 pb-3">
            <div>
              <CardTitle className="flex items-center gap-1.5 text-base">
                <TargetIcon className="h-4 w-4 text-primary" />
                {data?.title ?? 'Prediction surface'}
              </CardTitle>
              <p className="mt-0.5 text-xs text-muted-foreground">
                {PREDICTION_TARGET_META[target].description} · 250 m grid
              </p>
            </div>
            <div className="flex items-center gap-1.5">
              <ProvenanceBadge kind="model_output" label={surface.status === 'live' ? 'Live API' : 'Loading'} />
            </div>
          </CardHeader>
          <CardContent className="p-3 pt-0">
            {surface.status === 'loading' && !data ? (
              <div className="flex h-[600px] items-center justify-center rounded-xl border border-border bg-muted/20 text-xs text-muted-foreground">
                Training data loaded. Scoring the Indore grid…
              </div>
            ) : (
              <IndoreMap
                riskCells={risks}
                incidents={layers.incidents ? INCIDENTS : []}
                localities={LOCALITIES}
                theme="dark"
                height={600}
                layers={layers}
                selectedCellId={selectedId ?? undefined}
                onSelectCell={setSelectedId}
                legendLabel={`${data?.title ?? 'Prediction'} score`}
                ariaLabel={`${data?.title ?? 'Prediction'} map for Indore`}
              />
            )}
          </CardContent>
        </Card>

        <div className="space-y-3">
          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="flex items-center gap-1.5">
                <Layers className="h-3.5 w-3.5 text-primary" />
                Map layers
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-2.5">
              {(
                [
                  ['grid', 'Prediction squares'],
                  ['heatmap', 'Prediction blob'],
                  ['incidents', 'Simulated incidents'],
                  ['roads', 'Roads'],
                  ['waterlines', 'Waterlines'],
                  ['labels', 'Locality labels'],
                ] as const
              ).map(([key, label]) => (
                <div key={key} className="flex items-center justify-between gap-3">
                  <span className="text-xs">{label}</span>
                  <Switch
                    checked={layers[key]}
                    onCheckedChange={(checked) => setLayers((current) => ({ ...current, [key]: checked }))}
                    label={label}
                  />
                </div>
              ))}
              <Button variant="outline" size="sm" className="mt-1 w-full gap-1.5" onClick={resetView}>
                <RefreshCw className="h-3.5 w-3.5" />
                Reset view
              </Button>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-3">
              <CardTitle>Distribution</CardTitle>
            </CardHeader>
            <CardContent>
              {summary ? (
                <RiskDistribution
                  summary={{
                    meanProbability: summary.meanProbability,
                    counts: summary.counts,
                    criticalCells: summary.criticalCells,
                    highCells: summary.highCells,
                    totalCells: summary.totalCells,
                  }}
                  compact
                />
              ) : (
                <p className="text-xs text-muted-foreground">Waiting for the model…</p>
              )}
            </CardContent>
          </Card>

          <Card className="border-primary/20">
            <CardHeader className="pb-2">
              <CardTitle className="flex items-center gap-1.5">
                <BrainCircuit className="h-3.5 w-3.5 text-primary" />
                Model card
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 text-xs">
              <p className="font-medium">{data?.model.name ?? 'CivicLens incident-trained models'}</p>
              <p className="text-2xs leading-relaxed text-muted-foreground">
                {data?.model.algorithm ?? 'Loading the trained model card…'}
              </p>
              {data ? (
                <>
                  <div className="flex items-center justify-between gap-2 border-t border-border pt-2 text-2xs">
                    <span className="text-muted-foreground">Target</span>
                    <span className="font-medium">{data.title}</span>
                  </div>
                  <div className="flex items-center justify-between gap-2 text-2xs">
                    <span className="text-muted-foreground">Trained</span>
                    <span className="font-medium text-emerald-600">Yes · simulated labels</span>
                  </div>
                  <div className="flex items-center justify-between gap-2 text-2xs">
                    <span className="text-muted-foreground">Validated on Indore</span>
                    <span className="font-medium text-amber-600">No</span>
                  </div>
                  <div className="space-y-1 border-t border-border pt-2">
                    <p className="text-2xs font-medium">Held-out test metrics</p>
                    <MetricRow label="ROC-AUC" value={data.metrics.test.rocAuc.toFixed(3)} />
                    <MetricRow label="PR-AUC" value={data.metrics.test.prAuc.toFixed(3)} />
                    <MetricRow
                      label={`F1 at ${data.metrics.test.threshold.toFixed(2)}`}
                      value={data.metrics.test.f1.toFixed(3)}
                    />
                    <MetricRow label="Brier" value={data.metrics.test.brier.toFixed(3)} />
                  </div>
                  <div className="flex items-center justify-between gap-2 border-t border-border pt-2 text-2xs">
                    <span className="text-muted-foreground">Risk bands</span>
                    <span className="font-medium">Relative to Indore</span>
                  </div>
                  <p className="border-t border-border pt-2 text-[10px] leading-relaxed text-muted-foreground">
                    {data.labelDefinition}
                  </p>
                </>
              ) : null}
            </CardContent>
          </Card>

          <InlineNote tone="warning">
            <AlertTriangle className="mt-0.5 h-3 w-3 shrink-0" />
            Trained on simulated incident records. Probabilities are calibrated to that simulated
            prevalence; Low / Moderate / High / Critical are relative bands within the 1,887 Indore
            cells, not absolute flood or pavement probabilities. Contamination is a weak proxy screen,
            not a water-quality measurement.
          </InlineNote>
        </div>
      </div>

      <Card className="mt-4">
        <CardHeader className="pb-3">
          <CardTitle>Highest-scoring cells</CardTitle>
          <p className="text-xs text-muted-foreground">
            Ranked by {data?.title.toLowerCase() ?? 'prediction'} score. Select one to inspect its drivers.
          </p>
        </CardHeader>
        <CardContent className="grid gap-2 sm:grid-cols-2 xl:grid-cols-3">
          {(data?.topCells ?? []).slice(0, 9).map((cell) => (
            <PredictionCellButton
              key={cell.cellId}
              cell={cell}
              active={selectedId === cell.cellId}
              onSelect={() => setSelectedId(cell.cellId)}
            />
          ))}
        </CardContent>
      </Card>

      <Sheet open={Boolean(selected)} onOpenChange={(open) => !open && setSelectedId(null)}>
        <SheetBody>
          {selected && data ? (
            <PredictionPanel
              cell={selected}
              target={target}
              title={data.title}
              explanation={explanation}
              status={explainStatus}
              error={explainError}
              onRetry={surface.reload}
            />
          ) : null}
        </SheetBody>
      </Sheet>
    </>
  )
}

function MetricCard({ label, value, hint }: { label: string; value: string; hint: string }) {
  return (
    <div className="rounded-xl border border-border bg-card p-4">
      <p className="text-2xs font-medium uppercase tracking-wider text-muted-foreground">{label}</p>
      <p className="num mt-2 text-[26px] font-semibold leading-none">{value}</p>
      <p className="mt-2 text-2xs leading-relaxed text-muted-foreground">{hint}</p>
    </div>
  )
}

function MetricRow({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between gap-2 text-2xs">
      <span className="text-muted-foreground">{label}</span>
      <span className="num font-medium">{value}</span>
    </div>
  )
}

function PredictionCellButton({
  cell,
  active,
  onSelect,
}: {
  cell: PredictionCell
  active: boolean
  onSelect: () => void
}) {
  const locality = LOCALITIES.find((item) => item.id === cell.localityId)
  return (
    <button
      type="button"
      onClick={onSelect}
      className={cn(
        'flex items-center justify-between gap-2 rounded-lg border px-3 py-2 text-left transition-colors',
        active
          ? 'border-primary/40 bg-primary/10'
          : 'border-border bg-muted/20 hover:border-primary/30 hover:bg-muted/50',
      )}
    >
      <div className="min-w-0">
        <p className="truncate text-xs font-medium">{locality?.name ?? 'Indore'}</p>
        <p className="text-[10px] text-muted-foreground">Cell {cell.cellId}</p>
      </div>
      <div className="flex shrink-0 items-center gap-1.5">
        <span className="num text-xs font-semibold">{pct(cell.probability)}</span>
        <RiskBadge level={cell.level} showDot={false} />
      </div>
    </button>
  )
}

function PredictionPanel({
  cell,
  target,
  title,
  explanation,
  status,
  error,
  onRetry,
}: {
  cell: PredictionCell
  target: PredictionTarget
  title: string
  explanation: ExplanationResponse | null
  status: 'idle' | 'loading' | 'ready' | 'error'
  error: string | null
  onRetry: () => void
}) {
  const locality = LOCALITIES.find((item) => item.id === cell.localityId)
  const grid = GRID_BY_ID.get(cell.cellId)
  return (
    <div>
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-2xs font-medium uppercase tracking-wider text-muted-foreground">
            {title} · model output
          </p>
          <h3 className="mt-1 text-sm font-semibold">{locality?.name ?? 'Indore'}</h3>
          <p className="text-2xs text-muted-foreground">Cell {cell.cellId} · 250 m</p>
        </div>
        <RiskBadge level={cell.level} />
      </div>

      <div className="mt-4 flex items-center gap-4 rounded-xl border border-border bg-muted/20 p-3">
        <RiskGauge
          value={cell.probability}
          level={cell.level}
          size={104}
          label="Model score"
          display={pct(cell.probability)}
        />
        <div className="grid flex-1 gap-2 text-2xs">
          <div className="flex items-center justify-between gap-2">
            <span className="text-muted-foreground">Elevation</span>
            <span className="font-medium">{grid ? `${grid.elevation.toFixed(0)} m` : '—'}</span>
          </div>
          <div className="flex items-center justify-between gap-2">
            <span className="text-muted-foreground">Slope</span>
            <span className="font-medium">{grid ? `${grid.slope.toFixed(1)}°` : '—'}</span>
          </div>
          <div className="flex items-center justify-between gap-2">
            <span className="text-muted-foreground">Nearest waterway</span>
            <span className="font-medium">{grid ? `${grid.waterDistance} m` : '—'}</span>
          </div>
          <div className="flex items-center justify-between gap-2">
            <span className="text-muted-foreground">Data completeness</span>
            <span className="font-medium">{Math.round(cell.dataCompleteness * 100)}%</span>
          </div>
        </div>
      </div>

      <div className="mt-4">
        <p className="mb-2.5 text-2xs font-medium uppercase tracking-wider text-muted-foreground">
          Model drivers
        </p>
        <FactorBars factors={cell.factors} />
      </div>

      <div className="mt-4 rounded-xl border border-border bg-card p-3.5">
        <div className="flex items-center gap-1.5">
          <Sparkles className="h-3.5 w-3.5 text-primary" />
          <p className="text-2xs font-medium uppercase tracking-wider text-muted-foreground">
            Explanation
          </p>
          <span
            className={cn(
              'ml-auto rounded-full border px-1.5 py-0.5 text-[9px] font-medium',
              explanation?.provider === 'gemini'
                ? 'border-emerald-500/30 bg-emerald-500/10 text-emerald-700 dark:text-emerald-400'
                : 'border-amber-500/30 bg-amber-500/10 text-amber-700 dark:text-amber-400',
            )}
          >
            {status === 'loading'
              ? 'Generating…'
              : explanation?.provider === 'gemini'
                ? 'Gemini'
                : 'Rule-based fallback'}
          </span>
        </div>
        {status === 'loading' ? (
          <p className="mt-2 animate-pulse text-xs text-muted-foreground">
            Sending the computed cell facts to Gemini…
          </p>
        ) : explanation ? (
          <>
            <p className="mt-2 text-xs leading-relaxed text-foreground/90">{explanation.text}</p>
            <p className="mt-2 text-[10px] leading-relaxed text-muted-foreground">
              Grounded on the model score, drivers and label definition only. Generated{' '}
              {new Date(explanation.generatedAt).toLocaleString('en-IN')}.
            </p>
          </>
        ) : (
          <div className="mt-2 space-y-2">
            <p className="text-xs leading-relaxed text-muted-foreground">
              {error ?? 'The explanation service did not answer. The model score and drivers above are still valid.'}
            </p>
            <Button variant="outline" size="sm" className="gap-1.5" onClick={onRetry}>
              <RefreshCw className="h-3.5 w-3.5" />
              Retry
            </Button>
          </div>
        )}
      </div>

      <InlineNote tone={target === 'contamination' ? 'warning' : 'muted'} className="mt-4">
        <Info className="mt-0.5 h-3 w-3 shrink-0" />
        {target === 'contamination'
          ? 'Contamination uses a weak proxy label from waterlogging, drainage and garbage reports. No water-quality samples exist in this project; do not read this as a laboratory result.'
          : 'Prediction from a logistic model trained on simulated incident labels. Terrain and land-use inputs are public/simulated; live rainfall is not an input to this static surface. The risk badge is a band relative to other Indore cells.'}
      </InlineNote>
    </div>
  )
}
