# -*- coding: utf-8 -*-
"""Report content: Chapters 4-6."""

BLOCKS_B = [
    ("chapter", "CHAPTER 4: SYSTEM ARCHITECTURE & DESIGN"),

    ("h2", "4.1 High-Level System Architecture / Block Diagram"),
    ("p",
     "Civic Lens is a three-tier web system with a clear separation between presentation, API and data. "
     "The frontend is a single-page React application built by Vite. It never talks to a database or an "
     "external service directly; every read and write passes through the FastAPI backend, which owns "
     "validation, provenance and caching. The backend is stateless apart from a process-local cache, so it "
     "can be restarted without losing anything that is not already in SQLite. Figure 4.1 shows the layers "
     "and the direction of every dependency."),
    ("fig", "diagrams/fig-architecture.png", 6.1,
     "Figure 4.1: High-level system architecture. Arrows show the direction of calls; no lower layer calls upward."),
    ("p",
     "The presentation layer contains five surfaces: the landing page with role selection, the City Pulse "
     "page, the citizen portal, the authority portal and a shared component kit for maps, charts, cards and "
     "empty states. The API layer exposes eight router groups under /api/v1 plus the health and root "
     "endpoints. The domain layer holds the logic that is worth testing in isolation: the complaint state "
     "machine, the prototype scorer, the hydro-screening model, D8/TWI terrain analysis, the live weather "
     "cache, the Commons client and the city works registry. The data layer combines SQLite with bundled "
     "JSON datasets and curated assets. The external layer is called only on demand, never during "
     "application start-up."),
    ("p", "Five design principles shaped the architecture."),
    ("bullets", [
        "One boundary, one grid. Every feature - risk, complaints, photos, works - is expressed on the same 1,887-cell Indore grid, so layers can be joined without reconciliation.",
        "Provenance is data, not decoration. Responses carry a source and a status flag; the interface renders that flag next to the number it qualifies.",
        "Graceful degradation. Each live source fails independently. A missing weather call leaves the rest of the city page intact; an offline API leaves the landing page with a bundled fallback.",
        "No hidden compute at start-up. Network ingestion is an explicit command, not a side effect of booting the server. This keeps demos reproducible and avoids rate-limit surprises.",
        "Deterministic before predictive. The model that ships is a documented formula with fixed weights, not an opaque artefact whose behaviour cannot be explained in a viva.",
    ]),

    ("h2", "4.2 Process Flow & Control Diagrams"),
    ("p",
     "Two flows matter most: how the risk surface is produced, and how a complaint travels from a citizen "
     "to a resolved action. Figure 4.2 places them side by side because they meet at the same grid cell."),
    ("fig", "diagrams/fig-flow.png", 6.1,
     "Figure 4.2: The risk-surface pipeline and the citizen complaint journey. Both terminate on the same spatial unit."),
    ("p",
     "Risk surface request. The frontend calls GET /api/v1/risk/surface. If no rainfall parameters are "
     "supplied, the router asks the live weather service for the current 1 h, 3 h and 24 h totals. The "
     "service reads the cached Open-Meteo response if it is younger than five minutes, otherwise it fetches "
     "a new nowcast and updates the cache. The screening service then loads the terrain cache, the measured "
     "land-use shares and the grid, scores all 1,887 cells, classifies each one and returns a compact JSON "
     "payload of about 376 KB. The browser colours the grid and draws the top cells as ranked markers."),
    ("p",
     "Complaint creation. The citizen submits a title, description, category, locality, photo and map "
     "point. Pydantic validates the payload, and the service checks the point against the Indore boundary. "
     "An outside point is rejected with a 422 response and a human-readable reason. An inside point is "
     "snapped to the nearest grid cell; the cell supplies the locality if the citizen did not choose one. "
     "The service assigns a reference number, routes the complaint to a department, records the risk at "
     "the time of report, writes the complaint and its first timeline event in one transaction, and returns "
     "the created record. The authority queue reads the same row."),
    ("p",
     "Authority update. A status or priority change is validated against the allowed transition set, "
     "written to the complaint and appended as an event with the actor, timestamp and optional note. The "
     "event is never edited. The citizen detail page reads the same event list, so the two portals can "
     "never disagree about what happened."),
    ("p",
     "City Pulse load. The page issues four independent requests in parallel: live weather, risk surface, "
     "nearby photos and city works. Each has its own timeout and error state. A slow Commons lookup cannot "
     "block the weather card, and a failed works response cannot blank the map. This fan-out pattern is "
     "the main reason the page remains presentable on a poor network."),

    ("h2", "4.3 UML / Data Modeling Diagrams"),
    ("p",
     "The use-case model in Figure 4.3 defines two actors. The citizen can view the risk map and hotspots, "
     "report an issue, track a complaint and read locality-level guidance. The authority can view the "
     "intelligence dashboard, explore predictions, run a rainfall scenario and manage complaints and "
     "preventive actions. Both actors read the same risk surface; only the authority can change complaint "
     "state. Role selection is a navigation choice, not an authentication boundary, and the interface says "
     "so."),
    ("fig", "diagrams/fig-usecase.png", 5.5,
     "Figure 4.3: Use-case diagram for the citizen and authority actors."),
    ("p",
     "The entity-relationship model in Figure 4.4 shows the persistence layer. A complaint has many "
     "timeline events and belongs to one grid cell through linked_cell_id. Cell features store one "
     "land-use summary per cell. Weather observations and forecasts are keyed by local date. Ingestion runs "
     "record every batch job, and construction sites hold mapped OSM works. The figure shows key columns "
     "only; the full definitions follow in Section 4.4."),
    ("fig", "diagrams/fig-er.png", 6.0,
     "Figure 4.4: Entity-relationship diagram (key columns shown). Complaint events cascade on complaint deletion."),
    ("p",
     "At the class level, the backend is organised as thin routers over service modules, with SQLAlchemy "
     "models as the only persistence detail that services know about. Table 4.1 lists the main modules and "
     "their responsibilities."),
    ("table",
     "Table 4.1: Key modules and responsibilities",
     ["Module", "Location", "Responsibility"],
     [
         ["Grid and dataset", "app/geospatial/dataset.py", "Loads the bundled grid, localities, incidents and complaint seeds; provides lookup maps."],
         ["Risk service", "app/services/risk.py", "Prototype logistic scorer, thresholds, factor explanations and simulation."],
         ["Hydrology", "app/services/hydrology.py", "D8 flow direction, flow accumulation and Topographic Wetness Index over the grid."],
         ["Screening model", "app/services/susceptibility.py", "hydro-screening-0.2 score, rainfall factor, classification and model card."],
         ["Complaint service", "app/services/complaints.py", "Creation, boundary check, cell linkage, routing, status transitions and timeline."],
         ["Live weather", "app/services/live_weather.py", "Open-Meteo nowcast, IST handling and a five-minute TTL cache."],
         ["Media client", "app/services/commons.py", "Commons geosearch, relevance filtering, licence extraction and curated fallback."],
         ["City works", "app/services/city.py", "Sourced projects, OSM construction reads and merged work list."],
         ["Routers", "app/routers/*.py", "HTTP contracts, query validation and response serialisation."],
         ["Frontend hooks", "src/lib/use-*.ts", "Parallel live fetches with timeouts, reload and per-source error state."],
         ["Map component", "src/components/map/IndoreMap.tsx", "MapLibre initialisation, risk grid layers, markers and fallback background."],
     ],
     [1.35, 2.15, 3.0],
     9),
    ("p",
     "A typical authority request sequence is: the dashboard mounts and calls the risk summary; the API "
     "loads the cached terrain, reads measured land-use rows and scores the grid; the response returns a "
     "summary, counts by level and the top cells; the page renders stat cards and the map; the user clicks a "
     "hotspot; the cell detail endpoint returns the factor breakdown; the user opens the simulator, changes "
     "the 24 h rainfall, and posts to the simulate endpoint; the response returns a second surface and a "
     "delta, which the page renders as a before/after comparison."),

    ("h2", "4.4 Database / Storage Schema Design"),
    ("p",
     "The persistence layer is deliberately small: seven tables, all created by SQLAlchemy metadata on "
     "first run. Spatial reference data (the grid, localities and incidents) remain as versioned JSON "
     "files because they are read-only and easier to review in a diff than 1,887 rows. Table 4.2 "
     "summarises the tables."),
    ("table",
     "Table 4.2: Database tables",
     ["Table", "Purpose", "Key columns"],
     [
         ["complaints", "One row per citizen report, including location, routing and risk at report time.", "id (PK), ref (unique), status, priority, category, linked_cell_id, locality_id, created_at"],
         ["complaint_events", "Immutable timeline entries for a complaint.", "id (PK), complaint_id (FK, cascade), status, label, at, actor, note"],
         ["cell_features", "Measured OSM land-use shares per grid cell.", "cell_id (PK), built_up_share, green_share, water_share, samples, source"],
         ["weather_daily", "Observed daily weather for Indore.", "date (PK), precipitation_sum, rain_sum, temp_max, temp_min, source"],
         ["weather_forecast", "Forward daily forecast with a staleness flag.", "date (PK), precipitation_sum, precipitation_probability, temp_max, fetched_at"],
         ["ingestion_runs", "Audit trail for every ingestion batch.", "id (PK), source, status, started_at, records_written, detail"],
         ["construction_sites", "OSM construction features inside Indore.", "osm_id (PK), kind, name, lat, lng, fetched_at"],
     ],
     [1.25, 2.6, 2.65],
     9),
    ("p",
     "Several schema decisions are worth recording. Complaint identifiers are short strings with a "
     "human-readable reference (CLX-2026-0121) because citizens quote the reference, not a UUID. Status, "
     "priority, category and locality are indexed because every list view filters on them. The event table "
     "uses an auto-increment integer key and a cascade foreign key, so deleting a demo complaint cannot "
     "leave orphaned history. Dates and timestamps are stored as ISO-8601 strings in Indian Standard Time; "
     "this avoids a timezone dependency in the Windows virtual environment while keeping lexicographic "
     "order equal to chronological order. Missing weather readings stay NULL rather than being filled with "
     "zero, because a missing gauge is not the same as no rain."),
    ("p",
     "The model keeps the working set in memory. The terrain cache is computed once per process, the grid "
     "is a module-level list and the live weather response is held for five minutes. At the current scale "
     "this is faster and simpler than a spatial database. A production deployment with multiple wards, "
     "years of complaints and raster layers would move to PostgreSQL with PostGIS, add a materialised view "
     "for the risk surface and schedule ingestion with a job runner."),

    ("h2", "4.5 User Interface (UI/UX) Wireframes & Screen Layouts"),
    ("p",
     "The interface uses a dark editorial palette with a single warm accent, large numeric cards and a "
     "consistent left navigation. The design goal was legibility under a projector and in a field setting: "
     "high contrast, large tap targets, short labels and no decorative chart that does not answer a "
     "question. Every screen follows the same skeleton - page title, one-line purpose, status badge, then "
     "content in a twelve-column grid."),
    ("p",
     "Colour is used carefully. Risk levels run from teal through amber to red, but each level also carries "
     "a text label, a numeric range and a legend description. A colour-blind user can read the level "
     "without relying on hue. Model output is marked with a small MODEL chip, live data with LIVE, "
     "simulated data with SIM and sourced records with SOURCE. The chips are not decorative; they are the "
     "interface's contract about what a number means."),
    ("p",
     "Figure 4.5 shows the landing page. It is intentionally a role chooser, not a login screen: two large "
     "cards, a live rain badge, three statistics and a risk grid that agrees with the authority map. "
     "Figure 4.6 shows the authority overview, where the same surface is read as a management summary "
     "with counts, a trend chart and a ranked hotspot list."),
    ("fig", "screenshots/01-landing.png", 4.9,
     "Figure 4.5: Landing page with role selection, live rain badge and the Indore risk grid."),
    ("fig", "screenshots/11-authority-overview.png", 4.9,
     "Figure 4.6: Authority intelligence dashboard reading the live risk summary."),
    ("p",
     "Table 4.3 lists every user-facing route. The public routes need no role; citizen and authority "
     "routes are grouped under a shared layout with the same navigation and status badges."),
    ("table",
     "Table 4.3: User-facing routes",
     ["Route", "Portal", "Purpose"],
     [
         ["/", "Public", "Role selection, live rain badge, stats and a compact risk grid"],
         ["/city", "Public", "City Pulse: live weather, 24 h rain, risk ring, hotspots, works and photos"],
         ["/guide", "Public", "Two-minute explanation of the score, colours and data provenance"],
         ["/citizen", "Citizen", "Dashboard with the nearest risk, quick report and recent complaints"],
         ["/citizen/report", "Citizen", "Issue form with category, photo, map point and locality"],
         ["/citizen/complaints", "Citizen", "Searchable list of the citizen's reports"],
         ["/citizen/complaints/:id", "Citizen", "Complaint detail and event timeline"],
         ["/citizen/risk", "Citizen", "Locality risk, drivers and practical advice"],
         ["/authority", "Authority", "Intelligence dashboard with counts, trends and top hotspots"],
         ["/authority/risk-map", "Authority", "Future risk map with rainfall scenario controls"],
         ["/authority/predictions", "Authority", "Prediction explorer by locality, category and level"],
         ["/authority/infrastructure", "Authority", "Infrastructure context, sourced works and construction"],
         ["/authority/data", "Authority", "Data health, ingestion runs and coverage"],
         ["/authority/simulator", "Authority", "What-if rainfall simulator with before/after delta"],
         ["/authority/actions", "Authority", "Preventive action work list"],
         ["/authority/complaints", "Authority", "Complaint queue with filters and bulk view"],
     ],
     [2.05, 1.0, 3.45],
     9),
    ("p",
     "Accessibility was handled pragmatically: real controls, visible focus rings, text summaries for "
     "charts and a map fallback when tiles fail. Layout was checked at 360 px, 768 px and 1,440 px. No "
     "formal WCAG audit was performed, and the report does not claim conformance."),

    ("chapter", "CHAPTER 5: METHODOLOGY & IMPLEMENTATION"),

    ("h2", "5.1 Development Methodology"),
    ("p",
     "The project followed an incremental, data-first methodology. Each phase ended with a runnable system "
     "and a written record of what was real, what was simulated and what remained. This mattered because "
     "external services were intermittent: a phase that depended on a live Overpass response could not be "
     "the only deliverable. The fallback was always part of the design, not an afterthought."),
    ("table",
     "Table 5.1: Development phases and outputs",
     ["Phase", "Focus", "Main output", "Verification"],
     [
         ["1", "Foundation and domain model", "Vite/React shell, FastAPI skeleton, grid, localities, incidents, complaint schema", "TypeScript build, API smoke tests"],
         ["2", "Prototype intelligence", "Logistic scorer, risk map, citizen and authority portals, seed complaints", "Unit tests, manual walkthrough"],
         ["3", "Public data ingestion", "Open-Meteo archive and forecast, OSM land use, cell features, ingestion audit", "Ingestion runs, feature summary tests"],
         ["4", "Live city layer", "Live weather, risk surface, Commons photos, sourced works, City Pulse page", "Live endpoint tests, browser checks"],
         ["5", "Terrain model", "Copernicus DEM, D8/TWI hydrology, hydro-screening-0.2, model card", "Determinism and range tests"],
         ["6", "Hardening and report", "36 tests, lint clean, screenshots, documentation, this report", "pytest, ruff, oxlint, build, PDF review"],
     ],
     [0.6, 1.6, 2.6, 1.7],
     9),
    ("p",
     "Version control was used from the first commit. Work was committed in feature-sized units with "
     "messages that describe the behaviour added, not the files touched. The repository contains a setup "
     "script, a start script, a Docker Compose file and a README that documents every command. The "
     "database file, virtual environment, node_modules and environment files are ignored, so a fresh clone "
     "contains no secrets and no machine-specific state."),
    ("p",
     "Testing ran alongside development rather than at the end. A service was considered complete when its "
     "happy path, its boundary condition and its failure mode had a test. The model was tested for "
     "determinism and range, not for accuracy, because accuracy cannot be established without labels. The "
     "frontend was checked by building it, linting it and driving it with headless Chrome at the same "
     "viewport used for the report screenshots."),

    ("h2", "5.2 Module-Wise Implementation Details"),
    ("p", "The implementation is best understood as eight modules, each with a single reason to change."),
    ("table",
     "Table 5.2: Implementation modules",
     ["Module", "What it does", "Notable implementation detail"],
     [
         ["Spatial frame", "Defines 1,887 cells, 20 localities and 316 simulated incidents.", "Cells carry elevation, slope, impervious proxy, road density and locality id; all layers join on cell id."],
         ["Ingestion", "Pulls Open-Meteo archive/forecast and OSM land use; records each run.", "Idempotent upserts; an empty Overpass result is treated as failure so stored data are never wiped."],
         ["Land-use features", "Samples OSM polygons into per-cell built-up, green and water shares.", "632 polygons; 906 cells with any land use; 868 with built-up; shares normalised to the cell."],
         ["Terrain model", "Builds D8 directions, accumulation and TWI from Copernicus elevation.", "Cached once per process; sinks retain upstream area; slope floored at 0.2 degrees."],
         ["Screening model", "Combines wetness, built-up share, drainage gap, road density and rainfall.", "Weights fixed and published; output labelled trained false, validated false."],
         ["Complaint workflow", "Validates, locates, routes, stores and transitions complaints.", "Boundary check, nearest-cell snap, department routing, immutable events."],
         ["Live layer", "Serves current weather, nearby photos and sourced works.", "Five-minute weather cache; Commons geosearch with licence filtering and curated fallback."],
         ["Portals", "Renders 16 routes, maps, charts and forms.", "Parallel live hooks with per-source errors; bundled fallback scorer when the API is offline."],
     ],
     [1.15, 2.45, 2.9],
     9),
    ("p",
     "The spatial frame is the anchor. Each cell record contains its centre coordinate, elevation, slope, "
     "an impervious proxy, road density, locality id and a history weight. The 316 simulated incidents are "
     "clearly labelled as simulation and are used only to make the prototype scorer and the interface "
     "demonstrable; they are never presented as observed events. The 24 seed complaints, by contrast, are "
     "ordinary database rows created through the same service used by the citizen form, so the workflow "
     "they exercise is the real workflow."),
    ("p",
     "The ingestion module is intentionally conservative. Open-Meteo responses are stored exactly as "
     "reported, with missing values left NULL. Land-use polygons are fetched once and sampled locally, so "
     "a later Overpass outage does not change the risk surface. Every run writes an ingestion_runs row with "
     "a status, a count and a detail string. The data-health page reads those rows, which means the system "
     "can show when it last succeeded and what it wrote, rather than asserting that data are current."),
    ("p",
     "The live layer is the opposite: it is designed to be called on demand and to fail quickly. The "
     "weather service holds a five-minute cache keyed by coordinates and returns the cached payload with "
     "its fetch time. The Commons client searches geotagged images near a point, filters out irrelevant "
     "results, extracts the author and licence, and falls back to eight curated, attributed Indore "
     "photographs when fewer than three relevant nearby images exist. The city works registry merges four "
     "sourced projects with live OSM construction features and never invents a completion date."),

    ("h2", "5.3 Core Algorithms, Logic, and Workflow Integration"),
    ("p", "This section states the algorithms in the form in which they are implemented, so that the output can be reproduced and challenged."),
    ("p",
     "Grid construction and cell assignment. The study boundary is approximated by the bundled Indore "
     "grid, generated on a regular lattice of approximately 250 m spacing (0.00225 degrees of latitude and "
     "a longitude step adjusted for the local parallel). A candidate cell is retained if its centre lies "
     "inside the municipal boundary; 1,887 cells survive. A complaint coordinate is assigned to the cell "
     "with the smallest squared distance in degrees, which is sufficient at this scale. The cell supplies "
     "the locality unless the citizen explicitly chooses one."),
    ("p",
     "Land-use sampling. For each OpenStreetMap landuse polygon, the implementation computes the overlap "
     "with each cell using a point-in-polygon test on a dense sample of interior points, then divides the "
     "counts by the sample total. The result is a built-up share, a green share and a water share in the "
     "range 0 to 1. The ingestion summary reports roughly 32.7% built-up, 0.9% green and 0.1% water across "
     "sampled cells; the rest is unclassified or unmapped, which is why the measured-cell count is shown "
     "with the model output."),
    ("p",
     "D8 flow direction and accumulation. Let z(i) be the elevation of cell i, and let N(i) be its eight "
     "neighbours. For each neighbour j, the slope is"),
    ("formula", "s(i, j) = ( z(i) - z(j) ) / d(i, j),   where d = 250 m for orthogonal and 250 x sqrt(2) m for diagonal neighbours."),
    ("p",
     "The downstream cell is the neighbour with the largest positive slope; a cell with no lower neighbour "
     "is a sink and keeps its accumulated area. Cells are processed in descending elevation, so every "
     "donor is added before its receiver: A(j) = A(j) + A(i), starting from A = 1 for every cell. The "
     "implementation does not fill depressions; sinks are treated as real flat spots, which is appropriate "
     "for a screening index but would be corrected in a hydraulic model."),
    ("p", "Topographic Wetness Index. With a = A(i) x 250 m (upslope area in square metres) and beta the slope in degrees,"),
    ("formula", "TWI(i) = ln( a / tan(beta) ),   with beta floored at 0.2 degrees to avoid division by zero."),
    ("p",
     "TWI is then min-max normalised across the grid to a wetness rank W in 0 to 1, so that the logistic "
     "score is not dominated by the absolute scale of the terrain. W is a physical descriptor: high values "
     "mean flat ground with a large upstream contributing area, which is where water tends to collect."),
    ("p", "Rainfall factor. The live nowcast supplies 1 h, 3 h and 24 h rainfall. Each term is capped at 1.6 times a reference depth, and the three terms are combined as"),
    ("formula", "Rf = 0.45 x min(1.6, r1 / 25) + 0.25 x min(1.6, r3 / 45) + 0.45 x min(1.6, r24 / 120)."),
    ("p", "The weights favour the short intense burst and the daily accumulation over the three-hour total, which reflects the flashy nature of urban ponding. On a dry day all three terms are zero and Rf = 0."),
    ("p", "Screening score. For each cell, with B the measured built-up share (or the bundled proxy where no land use is mapped), G = 1 - min(1, distance to nearest waterway / 1500 m) the drainage gap, and Rd the road density,"),
    ("formula", "z = -4.9 + 2.6 W + 1.3 B + 0.9 G + 0.5 Rd + 2.0 Rf;    S = 1 / (1 + exp(-z))."),
    ("p",
     "S is a susceptibility index in 0 to 1, not a probability of a recorded flood. It is classified as low "
     "below 0.25, moderate from 0.25 to 0.5, high from 0.5 to 0.7 and critical at or above 0.7. The "
     "constants were chosen from published wetness and flash-flood screening practice and then reviewed "
     "for face validity against known low-lying parts of the city; they were not fitted to labels. That "
     "distinction is stated in the model card returned by every response."),
    ("p",
     "Worked example. On a dry day (r1 = r3 = r24 = 0), the live service returns a mean index of 0.1032 "
     "across 1,887 cells, with 906 cells carrying measured built-up share. The highest cell is I0494 at "
     "0.4485, classified high, driven by a high wetness rank, dense built-up share and proximity to a "
     "drainage line. Under a 60 mm 24 h scenario the mean rises and the number of high and critical cells "
     "increases, which is the expected monotonic behaviour and is covered by a test."),
    ("p",
     "Prototype scorer. The Phase 2 scorer remains in the codebase as a fallback and as a documented "
     "alternative. It uses a wider feature set, including 24 h, 3 h and 1 h rainfall, low elevation, "
     "flatness, drainage, imperviousness, road density, historical waterlogging and a locality bias:"),
    ("formula", "z = -5.35 + 1.2 R24 + 0.5 R3 + 0.3 R1 + 2.6 (1 - E) + 0.3 F + 0.55 (1 - D) + 0.7 I + 0.3 Rd + 1.0 H + 1.0 (S_l - 0.5)."),
    ("p",
     "The prototype is useful because it produces factor-level explanations and a simulator that the "
     "interface can show immediately. It is not the primary model because several of its inputs are "
     "simulated. The screening model replaced it as the public surface once the real DEM, OSM and live "
     "rainfall layers were available. Keeping both, clearly labelled, is a deliberate transparency choice."),
    ("p",
     "Simulation. The simulate endpoint accepts a rainfall scenario plus optional overrides and re-scores "
     "the grid without writing anything. It returns the new mean, level counts, the top cells and the "
     "delta against the current surface. The interface uses the delta to show which cells move from "
     "moderate to high or from high to critical, which is more useful to a duty officer than a single "
     "absolute number."),

    ("h2", "5.4 Key Code Snippets & API / Hardware Integration Highlights"),
    ("p", "The D8 core is compact enough to show in full. It iterates the eight neighbours, keeps the steepest positive gradient, and stores the downstream cell."),
    ("code",
     "for (row, col), cell in at.items():\n"
     "    best, best_gradient = None, 0.0\n"
     "    for d_row in (-1, 0, 1):\n"
     "        for d_col in (-1, 0, 1):\n"
     "            if d_row == 0 and d_col == 0:\n"
     "                continue\n"
     "            neighbour = at.get((row + d_row, col + d_col))\n"
     "            if neighbour is None:\n"
     "                continue\n"
     "            distance = DIAGONAL_M if (d_row and d_col) else CELL_SIZE_M\n"
     "            gradient = (cell[\"elevation\"] - neighbour[\"elevation\"]) / distance\n"
     "            if gradient > best_gradient:\n"
     "                best_gradient, best = gradient, (row + d_row, col + d_col)\n"
     "    downstream[(row, col)] = best"),
    ("p", "The screening score is a single expression, which makes it easy to audit and to explain in the interface:"),
    ("code",
     "drainage_gap = 1 - clamp(cell[\"waterDistance\"] / 1500, 0.0, 1.0)\n"
     "z = (\n"
     "    -4.9\n"
     "    + 2.6 * wetness\n"
     "    + 1.3 * built_up\n"
     "    + 0.9 * drainage_gap\n"
     "    + 0.5 * cell[\"roadDensity\"]\n"
     "    + 2.0 * rain_factor\n"
     ")\n"
     "probability = 1 / (1 + exp(-z))"),
    ("p",
     "The API exposes the model card, the input rainfall, the summary and the cell list in one response. "
     "The router below is the public surface used by every map in the product:"),
    ("code",
     "@router.get(\"/surface\")\n"
     "def risk_surface(\n"
     "    rain1h: float | None = None,\n"
     "    rain3h: float | None = None,\n"
     "    rain24h: float | None = None,\n"
     ") -> dict[str, Any]:\n"
     "    live = live_weather.current()\n"
     "    inputs = RainfallInputs(\n"
     "        rain1h=rain1h if rain1h is not None else live.rain1h,\n"
     "        rain3h=rain3h if rain3h is not None else live.rain3h,\n"
     "        rain24h=rain24h if rain24h is not None else live.rain24h,\n"
     "        source=\"live\" if rain1h is None else \"request\",\n"
     "    )\n"
     "    return compute_surface(inputs, measured_land_use())\n"),
    ("p",
     "Three external integrations carry most of the operational risk. Open-Meteo is called with current, "
     "minutely_15 and hourly fields for the Indore coordinates, and the response is cached for five "
     "minutes. Overpass is called with a relation-area query for the Indore relation rather than a bounding "
     "box, because the bounding box query times out; the response is parsed for construction tags and an "
     "empty result is treated as a failure so that a bad run cannot erase stored sites. Wikimedia Commons "
     "is called through the geosearch generator with a User-Agent that identifies the project and a contact "
     "URL, because the API rejects anonymous clients. Each integration has a timeout, a typed error and a "
     "fallback path."),
    ("fig", "screenshots/12-future-risk-map.png", 5.2,
     "Figure 5.1: Future risk map with the hydro-screening surface, legend and cell selection."),
    ("p",
     "The frontend integration follows the same principle. The City Pulse hook launches four requests in "
     "parallel, aborts each after twelve seconds and records an error per source rather than a single "
     "page-level failure. The landing page uses the live surface when the API is reachable and the bundled "
     "scorer otherwise."),

    ("chapter", "CHAPTER 6: TESTING, RESULTS & DISCUSSION"),

    ("h2", "6.1 Testing Strategy"),
    ("p",
     "Testing was designed around the question a reviewer should be able to ask: how do you know this "
     "works? Four levels were used. Unit tests check pure logic such as thresholds, rainfall factors, "
     "normalisation and complaint validation. Integration tests exercise the API through an HTTP client "
     "against a temporary database, so routing, serialisation and persistence are tested together. System "
     "checks drive the running application in a browser at three viewport sizes. User acceptance checks "
     "walk the two journeys end to end: a citizen report must appear in the authority queue and a status "
     "change must appear on the citizen timeline."),
    ("p",
     "The automated suite is pytest with FastAPI's TestClient; each module uses an isolated database "
     "created from the same metadata as production. The frontend is verified by a production build, oxlint "
     "and a headless Chrome script that records titles, headings, canvases, image loads and visible errors "
     "for 19 routes at 1,440 x 1,000."),
    ("table",
     "Table 6.1: Automated test suite",
     ["File", "Tests", "Coverage"],
     [
         ["test_complaints.py", "12", "Create, list, filter, detail, update, notes, boundary and validation"],
         ["test_health.py", "3", "Liveness, readiness and database check"],
         ["test_ingestion.py", "4", "Ingestion runs, feature summary, stored weather"],
         ["test_live.py", "6", "Hydrology, screening model, live weather, photo filtering, city works"],
         ["test_meta.py", "4", "Metadata, localities, grid and incidents"],
         ["test_risk.py", "7", "Surface, summary, cell detail and simulation"],
         ["Total", "36", "All passing; ruff reports no issues"],
     ],
     [1.7, 0.7, 4.1],
     9.5),

    ("h2", "6.2 Test Cases & Execution Summary Table"),
    ("p",
     "Table 6.2 lists representative cases from the suite and the manual acceptance pass. The expected "
     "result is stated before the observed result so that a failure would be unambiguous."),
    ("table",
     "Table 6.2: Representative test cases",
     ["ID", "Area", "Scenario", "Expected result", "Status"],
     [
         ["T-01", "Health", "GET /health", "200 with status ok", "Pass"],
         ["T-02", "Meta", "GET /api/v1/meta", "Model card present; trained and validated false", "Pass"],
         ["T-03", "Meta", "GET /api/v1/localities", "20 localities returned", "Pass"],
         ["T-04", "Meta", "GET /api/v1/grid", "1,887 cells with coordinates", "Pass"],
         ["T-05", "Incidents", "Filter by category waterlogging", "Only matching simulated incidents", "Pass"],
         ["T-06", "Complaints", "Create a valid report", "201, reference assigned, event written", "Pass"],
         ["T-07", "Complaints", "Create with a point outside Indore", "422 with boundary message", "Pass"],
         ["T-08", "Complaints", "Read detail after creation", "Timeline contains the creation event", "Pass"],
         ["T-09", "Complaints", "Patch status to in_progress", "Status updated; new event appended", "Pass"],
         ["T-10", "Complaints", "Patch to an unknown status", "422 validation error", "Pass"],
         ["T-11", "Complaints", "Add an authority note", "Note appears in timeline with actor", "Pass"],
         ["T-12", "Complaints", "List filtered by status and priority", "Only matching rows returned", "Pass"],
         ["T-13", "Risk", "GET /risk/surface", "1,887 scored cells and level counts", "Pass"],
         ["T-14", "Risk", "Check thresholds at 0.25, 0.5 and 0.7", "Correct level at each boundary", "Pass"],
         ["T-15", "Risk", "Simulate heavier 24 h rainfall", "Mean index and high counts increase", "Pass"],
         ["T-16", "Risk", "GET a single cell", "Factors and locality returned", "Pass"],
         ["T-17", "Hydrology", "Compute terrain twice", "Identical TWI and accumulation", "Pass"],
         ["T-18", "Screening", "Measured land use present", "Measured share used; source flagged", "Pass"],
         ["T-19", "Live", "GET /live/weather twice", "Second response served from cache", "Pass"],
         ["T-20", "Media", "Nearby photos", "Only licensed, relevant images with attribution", "Pass"],
         ["T-21", "City", "GET /city/works", "Four sourced projects; no invented dates", "Pass"],
         ["T-22", "Ingestion", "Read ingestion runs", "Runs ordered with status and counts", "Pass"],
         ["T-23", "Ingestion", "Feature summary", "906 cells with land use reported", "Pass"],
         ["T-24", "Weather", "Forecast staleness flag", "Stale when fetched more than 12 h ago", "Pass"],
     ],
     [0.55, 0.9, 2.0, 2.25, 0.65],
     8.5),
    ("p",
     "Three defects were found by testing and fixed. The first was a model bug: the surface endpoint treated "
     "every cell_features row as measured, so unmapped cells received a zero built-up share instead of the "
     "bundled proxy. Filtering to rows with a non-zero land-use share changed the dry-day mean from 7.76% "
     "to 10.32% and the top cell from I1740 to I0494. The second was a map visibility problem: the "
     "basemap style could load after the risk layer and leave a blank canvas. A plain fallback background "
     "and an explicit layer order fixed it. The third was a timezone failure on Windows, where the "
     "virtual environment lacked the tzdata package; a fixed IST offset removed the dependency. All three "
     "are recorded here because a report that lists only passing tests is not credible."),

    ("h2", "6.3 Output Screenshots & Working Demonstration"),
    ("p",
     "The screenshots in this section were captured from the running system on the same day as the final "
     "test run. They show the citizen journey, the authority intelligence views and the live city layer. "
     "The data visible in them include live weather, the current risk surface, the 24 seed complaints and "
     "the eight curated photographs; the simulated incidents are labelled as simulation wherever they "
     "appear."),
    ("fig", "screenshots/02-city-weather.png", 5.2,
     "Figure 6.1: City Pulse with live temperature, 24-hour rainfall and the current risk ring."),
    ("fig", "screenshots/07-citizen-report.png", 5.2,
     "Figure 6.2: Report form with category, locality, map point and photo upload."),
    ("fig", "screenshots/09-complaint-detail.png", 5.2,
     "Figure 6.3: Complaint detail with the shared event timeline."),
    ("fig", "screenshots/10-locality-risk.png", 5.2,
     "Figure 6.4: Locality risk view with drivers and plain-language advice."),
    ("fig", "screenshots/16-simulator.png", 5.2,
     "Figure 6.5: What-if simulator showing the change produced by heavier rainfall."),
    ("fig", "screenshots/18-complaint-management.png", 5.2,
     "Figure 6.6: Authority complaint queue with filters and status controls."),
    ("p",
     "The acceptance walkthrough confirmed the loop. A complaint filed inside the boundary received the "
     "next reference, linked to cell I0494 and appeared at the top of the authority queue. Changing it to "
     "inspection_scheduled with a note produced a second event on the citizen timeline. A report outside "
     "the boundary was rejected, and the map, simulator and locality page agreed on the same cell values."),

    ("h2", "6.4 Performance Evaluation & Comparative Results"),
    ("p",
     "Performance was measured on the development laptop with the backend and frontend running locally. "
     "Each endpoint was called repeatedly after warm-up; the figures below are representative medians, not "
     "benchmarks. They are sufficient to show that the architecture is not the bottleneck at this scale."),
    ("table",
     "Table 6.3: Observed API performance",
     ["Endpoint", "Observed time", "Payload", "Notes"],
     [
         ["GET /health", "4-40 ms", "81 B", "Cold start excluded"],
         ["GET /api/v1/meta", "37 ms", "11 KB", "Model card and grid metadata"],
         ["GET /api/v1/localities", "4 ms", "6 KB", "Static dataset"],
         ["GET /api/v1/risk/surface", "184-216 ms", "376 KB", "1,887 cells, 12 top cells"],
         ["GET /api/v1/risk/summary", "216 ms", "10 KB", "Compact dashboard payload"],
         ["GET /api/v1/live/weather (cold)", "1.6 s", "2 KB", "External Open-Meteo call"],
         ["GET /api/v1/live/weather (cached)", "94 ms", "2 KB", "Five-minute TTL"],
         ["GET /api/v1/media/nearby", "72 ms warm", "Small", "Commons geosearch; cold call is slower"],
         ["GET /api/v1/weather/forecast", "7 ms", "Stored", "SQLite read"],
         ["GET /api/v1/complaints", "42 ms", "31 KB", "24 seed complaints"],
     ],
     [2.3, 1.15, 0.9, 2.15],
     9),
    ("p",
     "The risk surface is the heaviest computation and still returns in about a fifth of a second because "
     "the terrain is cached and the per-cell arithmetic is trivial. The 376 KB payload is the largest "
     "response; it is acceptable on a local network but would be compressed or paginated in production. "
     "The cold weather call is dominated by the external service, which is exactly why the five-minute "
     "cache exists. A failed external call degrades one card, not the page."),
    ("p",
     "Table 6.4 compares Civic Lens with the alternatives from Chapter 2 on the dimensions that determine "
     "whether a ward officer could actually use it. The comparison is qualitative; it is not an accuracy "
     "benchmark, because no common labelled dataset exists."),
    ("table",
     "Table 6.4: Qualitative comparison of deployed options",
     ["Criterion", "Municipal portal", "Flood Hub / hydraulic", "Civic Lens"],
     [
         ["Spatial resolution", "Point of complaint", "River reach or basin", "250 m cell and locality"],
         ["Forward-looking signal", "None", "Yes, calibrated", "Screening index, uncalibrated"],
         ["Explanation", "Status labels", "Expert model output", "Named factors and weights"],
         ["Citizen loop", "Status only", "None", "Report, track and read guidance"],
         ["Authority action loop", "Manual register", "Separate systems", "Work list, simulator and queue"],
         ["Data requirement", "Complaint record", "Gauges, cross-sections, calibration", "Open DEM, OSM, live rainfall"],
         ["Licence cost", "Existing", "Service or software cost", "Zero"],
         ["Indore fit", "High for transactions", "Low at street scale", "Built for Indore"],
     ],
     [1.35, 1.5, 1.7, 1.95],
     8.5),
    ("p",
     "The results support three conclusions. Functionally, the two portals close the loop: a report becomes "
     "a queue item, a queue action becomes a citizen-visible event, and both reference the same cell. "
     "Operationally, the system runs on free services and a laptop, with graceful failure and visible "
     "provenance. Analytically, the surface is stable and explainable, but it is not validated. The mean "
     "dry-day index of 10.32% and the top cell at 44.85% are reproducible outputs of a fixed formula, not "
     "measurements of flood probability."),
    ("p",
     "What testing does not prove is as important as what it does. It does not prove predictive accuracy, "
     "because there are no verified Indore waterlogging labels. It does not prove production scalability, "
     "because SQLite and a single process are demonstration choices. It does not prove accessibility "
     "conformance, because the checks were manual. It does not prove the correctness of OpenStreetMap, "
     "Copernicus or Open-Meteo data. These limits are stated in the README, the model card and this report "
     "rather than implied away."),

    ("h2", "6.5 Threats to Validity"),
    ("p",
     "Conclusion validity. Every quantitative claim in this report is bounded by the absence of verified "
     "labels. The dry-day mean of 10.32% and the top cell at 44.85% are reproducible for a fixed formula "
     "and fixed inputs, but they are not estimates of observed flood frequency. A statement such as "
     "\"cell I0494 floods once in three years\" would be unsupported by this work."),
    ("p",
     "Construct validity. The index measures terrain wetness, built-up share, drainage proximity, road "
     "density and rainfall. These are accepted conditioning factors in the flood-susceptibility "
     "literature, but they remain proxies. A blocked storm drain, a missing outfall or a silted culvert "
     "can pond water on ground the index calls safe, and a well-drained low-lying street may never flood. "
     "The model therefore measures exposure to the conditions that produce waterlogging, not waterlogging "
     "itself."),
    ("p",
     "Internal validity. Land-use shares come from OpenStreetMap, whose completeness varies across the "
     "city. Only 906 of 1,887 cells carry any mapped land use, so a cell without a polygon is scored with "
     "a proxy rather than a measured value; every response therefore reports the measured-cell count. "
     "The terrain input is a 30 m DEM resampled to 250 m, which smooths drains and small depressions. "
     "Rainfall comes from a gridded service rather than an Indore gauge, so a convective cell can be "
     "missed entirely."),
    ("p",
     "External validity. The study covers one city and one monsoon climate. The pipeline would transfer "
     "to another Indian city through a different boundary and data adapter, but the weights would not. "
     "They reflect published screening practice adjusted for this terrain, not a calibrated model, and "
     "should be re-examined before use elsewhere."),
    ("p",
     "Reliability of the evidence base. The automated suite proves that the code behaves as specified, "
     "not that the specification is right. The complaint workflow, the API contracts and the model's "
     "determinism are tested; the choice of weights is a judgement recorded in the model card. Where "
     "judgement is involved, the report states the reasoning rather than presenting the number as a "
     "measurement."),
    ("p",
     "These threats do not invalidate a screening tool whose purpose is to rank locations for inspection. "
     "They define the boundary of its claims and set the agenda for the work described in Chapter 7."),
]
