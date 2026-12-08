# -*- coding: utf-8 -*-
"""Report content: Chapters 7-8, appendix and bibliography."""

BLOCKS_C = [
    ("chapter", "CHAPTER 7: CONCLUSION & FUTURE SCOPE"),

    ("h2", "7.1 Summary of Work & Key Achievements"),
    ("p",
     "CivicLens set out to connect four things that are usually separate in an Indian city: open geospatial "
     "evidence, a forward-looking prediction, a plain-language explanation and a citizen complaint loop. "
     "The delivered system does that for one city, on one grid, with data that a student can actually "
     "obtain. A 250 m grid of 1,887 cells covers Indore and is shared by every layer. Real land use from "
     "OpenStreetMap, real elevation from the Copernicus DEM and live rainfall from Open-Meteo provide the "
     "features; three supervised heads estimate waterlogging, road damage and contamination exposure; and "
     "Gemini explains a selected cell using only the computed facts. Two role-based portals expose the "
     "result as a map, a dashboard, a report form, a work list and a simulator. The code is typed, tested, "
     "lint-clean and documented."),
    ("p", "The achievements that can be defended without qualification are functional and methodological:"),
    ("bullets", [
        "A working two-portal product with 16 user-facing routes, a shared grid and a shared complaint timeline.",
        "A real data pipeline: 30 days of observed weather, 7 days of forecast, 632 OSM land-use polygons, 1,887 cells and an ingestion audit trail.",
        "Three trained logistic-regression heads fitted on 316 simulated incident records with a stratified 70/15/15 split, balanced weights and an intercept prior correction.",
        "A measured, honest evaluation: held-out ROC-AUC 0.655 for waterlogging, 0.614 for road damage and 0.641 for the contamination proxy, reported as simulated-label results rather than real Indore accuracy.",
        "Relative risk bands derived from the calibrated grid (top 3% critical, next 12% high, next 25% moderate) so the map remains readable without pretending a probability is a forecast.",
        "A grounded explanation layer: Gemini receives a compact JSON context of scores, drivers and caveats, with a deterministic rule-based fallback when the key or service is unavailable.",
        "A prediction map that switches between the three heads, toggles roads and waterlines on the basemap, and reads every number from the same versioned artefact as the API.",
        "A complaint workflow that survives the full journey from citizen form to authority action and back, with immutable events.",
        "44 passing backend tests, a clean ruff run, a successful production build and 19 captured browser screenshots.",
        "A provenance-first interface that labels verified, derived, simulated and modelled data on every screen.",
    ]),
    ("p",
     "The system also produced a useful negative result. The search for verified, geocoded Indore "
     "waterlogging, road-damage and water-quality records found none that were open and trustworthy. The "
     "heads are therefore fitted on simulated incidents, and the artefact, the API and every screen say "
     "so. That absence remains the binding constraint: not algorithms, but labels. Training on simulated "
     "records proves the pipeline, the calibration and the interface; it does not prove that the same "
     "coefficients would rank real streets correctly."),

    ("h2", "7.2 Challenges Faced & Lessons Learned (Skill Reflection)"),
    ("p",
     "Overpass availability. The Overpass API was frequently at capacity and the bounding-box query for "
     "Indore timed out. A relation-area query worked but could take a minute or more, and mirrors were "
     "unreliable. The lesson was to treat external data as a cacheable asset, not a live dependency: the "
     "ingestion job stores what it fetches, an empty response is treated as failure, and the product keeps "
     "working when the source is down."),
    ("p",
     "Label scarcity. The first instinct was to train a classifier on the 316 incidents, and that is what "
     "the delivered system does. The uncomfortable discovery was that those incidents are simulated. A "
     "model trained on them can report a respectable ROC-AUC while saying nothing about real Indore. The "
     "project therefore reports every metric as a simulated-label result, keeps the label definition and "
     "the weak contamination proxy in the model card, and refuses to describe the output as a validated "
     "flood or pavement forecast. The lesson was that training is easy to demonstrate and validation is "
     "the part that costs data."),
    ("p",
     "A calibration bug worth keeping. The first weighted logistic fit returned a mean probability near "
     "0.49 while the simulated prevalence was about 0.11, so roughly forty percent of the grid landed in "
     "the high band. The ranking was fine; the numbers were not. An intercept prior correction restored "
     "the observed prevalence without changing ROC-AUC, and the fixed risk cuts were then replaced by "
     "percentile bands so the map remained readable. The lesson was that a model can rank well and still "
     "be unusable: calibration, threshold choice and display are part of the model, not presentation "
     "details added afterwards."),
    ("p",
     "Map visibility. On some loads the basemap arrived after the risk layer and left a blank canvas, which "
     "is fatal for a map-first product. A plain background, an explicit layer order and a retry on style "
     "load fixed it. The lesson was that a map is an asynchronous component with several failure points, "
     "and the empty state deserves as much design attention as the happy path."),
    ("p",
     "Photos, licensing and environment. Wikimedia Commons has no geotagged archive of Indore potholes, "
     "and the API rejects requests without a descriptive User-Agent; the project now sends the repository "
     "URL in that header and labels the curated Indore photographs it falls back to. Real, licensed Indore "
     "photographs are therefore used as nearby illustrations, attributed and explicitly not presented as a "
     "record of the defect. A Windows virtual environment also lacked the tzdata package, so a fixed IST "
     "offset replaced the zone lookup. The lessons were that honest framing is part of the feature and that "
     "environment determinism deserves early attention."),
    ("p",
     "Scope discipline. The temptation to overclaim the trained model, add authentication, a mobile app and "
     "a second city was constant. Keeping the boundary at Indore, the labels explicitly simulated and the "
     "output explicitly a relative ranking made it possible to finish, test and explain the system. The "
     "lesson is that a defensible scope is a design decision, not a limitation to apologise for."),

    ("h2", "7.3 Future Enhancements & Scalability Roadmap"),
    ("p",
     "The roadmap is ordered by dependency, not ambition. The first item unlocks the rest."),
    ("table",
     "Table 7.1: Future roadmap",
     ["Phase", "Enhancement", "Why it matters", "Dependency"],
     [
         ["A", "Build a verified Indore label inventory from municipal records, field surveys and citizen confirmations.", "Provides the ground truth needed to validate any of the three heads.", "Data-sharing agreement and field validation"],
         ["B", "Re-fit and validate on real labels with spatial and temporal cross-validation, and report calibration on a held-out period.", "Turns a simulated-label demonstration into a measurable predictor.", "Phase A labels"],
         ["C", "Add live rainfall, forecast and antecedent-moisture features to the heads.", "Moves from static susceptibility to a time-varying prediction.", "Weather archive and Phase B validation"],
         ["D", "Add authentication, roles and an audit identity for authority actions.", "Required before any real deployment or personal data.", "Identity provider and privacy policy"],
         ["E", "Migrate to PostgreSQL with PostGIS and schedule ingestion.", "Supports multiple years, concurrent users and spatial queries.", "Phase D deployment"],
         ["F", "Integrate drain and culvert assets, water-level sensors and IMD gauge data.", "Moves from terrain and report proxies toward hydraulic diagnosis.", "Municipal asset registry"],
         ["G", "Expand the Gemini assistant with retrieval, multilingual output and stricter evaluation of groundedness.", "Explains risk conversationally without inventing numbers.", "Phase A-D content and guardrails"],
         ["H", "Extend the pattern to a second city with a configurable boundary and data adapter.", "Tests whether the architecture generalises.", "Stable Indore deployment"],
     ],
     [0.6, 2.35, 2.15, 1.4],
     9),
    ("p",
     "Two cautions follow. A model should not be described as validated until real labels exist; until then, "
     "the simulated metrics and the relative bands are the honest artefact. And an LLM assistant should "
     "only retrieve and explain values produced by the trained services, never generate risk numbers of its "
     "own. The delivered explanation layer already follows the second rule; the first is the reason Phase A "
     "comes before Phase B."),

    ("h2", "7.4 Deployment Risks, Cost and Governance"),
    ("p",
     "Cost is often the first question a municipal reviewer asks, and the answer is unusually simple here. "
     "The licence cost of the delivered stack is zero: OpenStreetMap is ODbL, the Copernicus DEM is free "
     "for civilian use, Open-Meteo's non-commercial tier is keyless, OpenFreeMap serves free tiles and "
     "MapLibre, FastAPI, React and SQLite are open source. A pilot would add hosting, a domain, staff "
     "training and a support arrangement, but none of those is a per-seat licence. The real cost is "
     "curation: someone has to keep the land-use and drain data current, and that labour is what a "
     "municipal budget must actually plan for."),
    ("p",
     "Governance is the harder question. A prediction can influence which lane is inspected first, so a "
     "citizen or ward officer must be able to ask why a cell is coloured red and receive an answer in "
     "terms of elevation, drainage distance, road density, built-up share and the locality prior. The "
     "factor list in the API, the model card and the Gemini explanation exist for that purpose. Before any "
     "pilot use, three conditions should hold: a named owner for the model, a documented dispute route for "
     "a contested score, and a retention policy for complaint data. Table 7.2 summarises the operational "
     "risks and the mitigation already built in or still required."),
    ("table",
     "Table 7.2: Deployment risks and mitigations",
     ["Risk", "Effect on the service", "Mitigation"],
     [
         ["Overpass or Commons outage", "Missing construction sites or photographs", "Cached assets, curated fallbacks and empty responses treated as failures"],
         ["Open-Meteo latency or limit", "Slow first load of the live layer", "Five-minute cache, per-card error state and a bundled fallback"],
         ["Gemini outage, key loss or cost", "No generated explanation", "One retry, sanitised errors, one-hour cache and a deterministic rule-based fallback"],
         ["Unmapped land use", "Prediction under- or over-estimated", "Measured-cell count reported with every response; proxy fallback flagged"],
         ["No verified labels", "Real-world accuracy cannot be measured", "Metrics labelled simulated, relative bands and model-card caveats; no real-world accuracy claim"],
         ["Probabilities read as forecasts", "Operational decisions based on a ranking", "Bands are percentiles of the grid; live rainfall is shown separately and is not an input"],
         ["Stale model artefact", "Map and report disagree with code", "Versioned artefact, persisted bands and threshold, and a retrain command in the appendix"],
         ["Personal data in complaints", "Privacy and retention exposure", "No authentication in the demo; a pilot needs notice, consent and retention rules"],
         ["Single-process SQLite", "Concurrent writes and long-term growth", "PostgreSQL with PostGIS and a scheduled job runner before a multi-ward rollout"],
         ["Contested score", "Loss of trust in the map", "Named model owner, factor-level explanation and a documented dispute route"],
     ],
     [1.5, 2.0, 3.0],
     9),
    ("p",
     "None of these mitigations turns the ranking into a validated predictor. They make the system operable "
     "and contestable, which is the minimum standard for public-sector software. The sequence matters: "
     "labels first, then validation, then authentication, then a spatial database, then a second city. "
     "Attempting that order in reverse is how pilots become demos that never ship."),

    ("chapter", "CHAPTER 8: LEARNING OUTCOME"),

    ("p",
     "The Integrated Skill Project was designed to demonstrate programme outcomes in a single artefact. "
     "The paragraphs below map what was learned to the abilities the project actually exercised."),
    ("p",
     "Engineering knowledge and problem analysis. The project began with an ambiguous urban problem and "
     "ended with a specified system. Translating \"waterlogging is a problem\" into a grid, a set of "
     "conditioning features, three label definitions, an evaluation split and a model card required the "
     "kind of decomposition that engineering education describes but rarely demands end to end. Building "
     "the heads also forced a working understanding of class imbalance, logistic regression, calibration, "
     "threshold selection and the difference between a ranking metric and a usable probability. The most "
     "valuable analytical lesson was learning to distinguish what can be computed, what can be trained and "
     "what can actually be claimed."),
    ("p",
     "Design and development of solutions. Building two portals forced a constant negotiation between "
     "completeness and clarity. A dashboard can show twenty charts; a duty officer needs five numbers and "
     "a work list. Designing for a citizen with a phone in the rain, and for an official at a desk, from "
     "the same data, was the central design challenge. The component library, the route structure, the "
     "provenance chips and the three-target prediction map are the visible result of that negotiation."),
    ("p",
     "Modern tool usage. The project used a contemporary stack rather than a classroom one: React 19, "
     "TypeScript, Vite, Tailwind, MapLibre, Recharts, FastAPI, Pydantic, SQLAlchemy, pytest, ruff and Git, "
     "plus the Gemini API for grounded explanations. The training code is deliberately dependency-light: "
     "iteratively reweighted least squares in pure Python, so the model can be audited and retrained "
     "without a scientific stack. Each tool was chosen for a reason and documented. Working with real HTTP "
     "APIs, rate limits, User-Agent policies, licence metadata and an LLM that must not invent facts was a "
     "lesson in the difference between a tutorial integration and a resilient one."),
    ("p",
     "The engineer and society. A risk map is not neutral. It can direct resources toward a neighbourhood "
     "or stigmatise it, and a simulated-label score presented as a real probability can mislead. The "
     "decision to label the model, expose its drivers, show the measured-cell count, publish the held-out "
     "metrics with their provenance and warn that contamination is a proxy was an ethical decision as much "
     "as a technical one. The project taught that public-interest software needs a theory of harm, not only "
     "a feature list."),
    ("p",
     "Communication and teamwork. The report, the guide page, the model card, the README and the viva walkthrough are "
     "five different explanations of the same system for five different readers. Writing them forced a "
     "clarity that the code alone did not. Although the project was individual, it depended on the open "
     "work of many communities - OpenStreetMap contributors, Copernicus, Open-Meteo, Wikimedia "
     "photographers and the maintainers of every library used - and acknowledging that debt is part of "
     "professional communication."),
    ("p",
     "Life-long learning and project management. The most transferable skill was learning to learn under "
     "constraint: reading a DEM handbook, a flow-accumulation paper and an API licence in the same week, "
     "then deciding what was necessary for the next increment. Phased delivery, version control, tests and "
     "documentation kept a semester-sized project from becoming an unbounded one."),
    ("p",
     "In conclusion, CivicLens is a small system with a large surface area: geospatial analysis, supervised "
     "learning, web engineering, data provenance, product design and public ethics. It does not claim "
     "validated prediction. It claims a trained, calibrated and reproducible ranking on simulated labels, "
     "a grounded explanation of every cell, and a shorter loop between citizen and authority. That is a "
     "modest but genuine contribution."),

    ("chapter", "APPENDIX"),

    ("h2", "Appendix A: API Catalogue"),
    ("p",
     "All endpoints are served under http://127.0.0.1:8000. Query parameters use snake_case; JSON responses "
     "use camelCase. Interactive documentation is available at /docs."),
    ("table",
     "Table A.1: API endpoints",
     ["Method", "Path", "Purpose"],
     [
         ["GET", "/health", "Liveness check"],
         ["GET", "/health/ready", "Database readiness"],
         ["GET", "/api/v1/meta", "Model card, grid metadata, provenance and disclaimers"],
         ["GET", "/api/v1/localities", "20 Indore localities"],
         ["GET", "/api/v1/grid", "1,887 grid cells and metadata"],
         ["GET", "/api/v1/incidents", "Simulated incidents, filterable by category"],
         ["GET", "/api/v1/complaints", "List with status, priority, category and search filters"],
         ["POST", "/api/v1/complaints", "Create a complaint and link it to a cell"],
         ["GET", "/api/v1/complaints/{id}", "Complaint detail with timeline"],
         ["PATCH", "/api/v1/complaints/{id}", "Update status or priority and append an event"],
         ["POST", "/api/v1/complaints/{id}/notes", "Add a timeline note"],
         ["GET", "/api/v1/risk", "Full prototype risk surface"],
         ["GET", "/api/v1/risk/summary", "Compact summary and top cells"],
         ["GET", "/api/v1/risk/surface", "hydro-screening-0.2 surface with live rain"],
         ["GET", "/api/v1/risk/cells/{cell_id}", "Single cell with factors"],
         ["POST", "/api/v1/risk/simulate", "Re-score under a rainfall scenario"],
         ["GET", "/api/v1/predictions/surface", "Trained surface for one of the three heads, with model card and bands"],
         ["GET", "/api/v1/predictions/models", "Model cards and held-out metrics for all three heads"],
         ["GET", "/api/v1/predictions/cells/{cell_id}", "One cell's probability, band and factor shares"],
         ["POST", "/api/v1/assistant/explain", "Grounded Gemini explanation for a cell and target"],
         ["GET", "/api/v1/weather/daily", "Stored daily weather"],
         ["GET", "/api/v1/weather/forecast", "Stored forecast with staleness flag"],
         ["GET", "/api/v1/ingestion/runs", "Ingestion audit trail"],
         ["GET", "/api/v1/ingestion/features/summary", "Land-use coverage summary"],
         ["GET", "/api/v1/ingestion/features/{cell_id}", "Land-use shares for one cell"],
         ["GET", "/api/v1/live/weather", "Current conditions and nowcast"],
         ["GET", "/api/v1/media/nearby", "Licensed Commons photos near a point"],
         ["GET", "/api/v1/city/works", "Sourced projects and mapped construction"],
     ],
     [0.7, 2.6, 3.2],
     8.5),

    ("h2", "Appendix B: Command Reference"),
    ("table",
     "Table B.1: Setup and operation commands",
     ["Task", "Command"],
     [
         ["Create the backend environment", "python -m venv .venv; .venv\\Scripts\\pip install -r requirements.txt"],
         ["Run the API", ".venv\\Scripts\\python -m uvicorn app.main:app --reload --port 8000"],
         ["Run the frontend", "cd frontend; npm install; npm run dev"],
         ["Ingest weather", ".venv\\Scripts\\python -m app.ingestion.cli weather"],
         ["Ingest land use", ".venv\\Scripts\\python -m app.ingestion.cli landuse"],
         ["Ingest construction", ".venv\\Scripts\\python -m app.ingestion.cli works"],
         ["Train the three prediction heads", ".venv\\Scripts\\python -m app.services.training"],
         ["Run tests", ".venv\\Scripts\\python -m pytest -q"],
         ["Lint the backend", ".venv\\Scripts\\ruff check app tests"],
         ["Build the frontend", "cd frontend; npm run build"],
     ],
     [2.0, 4.5],
     9),

    ("chapter", "BIBLIOGRAPHY AND REFERENCE"),

    ("p", "The following sources were used for data, methods, platform documentation and context. Web sources were accessed during the project period, July to December 2026."),
    ("refs", [
        "Indore Municipal Corporation. Citizen services and municipal information. https://www.imcindore.mp.gov.in",
        "Ministry of Housing and Urban Affairs, Government of India. Swachh Survekshan framework and results. https://swachhbharatmission.ddws.gov.in",
        "National Disaster Management Authority, Government of India. National Guidelines on Urban Flooding, 2010.",
        "Office of the Registrar General and Census Commissioner, India. Census of India 2011, Indore district profile.",
        "India Meteorological Department. Monsoon rainfall and district weather summaries. https://mausam.imd.gov.in",
        "Open-Meteo. Weather API documentation: current, minutely_15, hourly and archive endpoints. https://open-meteo.com/en/docs",
        "Copernicus Programme. Copernicus DEM product handbook and elevation data. https://www.copernicus.eu",
        "OpenStreetMap contributors. OpenStreetMap data and wiki, under the Open Database Licence. https://www.openstreetmap.org",
        "Overpass API. Query language and relation-area queries. https://wiki.openstreetmap.org/wiki/Overpass_API",
        "Wikimedia Commons. API and licensing guidance for geosearch and image reuse. https://commons.wikimedia.org",
        "MapLibre. MapLibre GL JS documentation. https://maplibre.org",
        "OpenFreeMap. Free vector basemap styles. https://openfreemap.org",
        "O'Callaghan, J. F., and Mark, D. M. (1984). The extraction of drainage networks from digital elevation data. Computer Vision, Graphics, and Image Processing, 28(3), 323-344.",
        "Beven, K. J., and Kirkby, M. J. (1979). A physically based, variable contributing area model of basin hydrology. Hydrological Sciences Bulletin, 24(1), 43-69.",
        "Tarboton, D. G. (1997). A new method for the determination of flow directions and upslope areas in grid digital elevation models. Water Resources Research, 33(2), 309-319.",
        "Nobre, A. D., et al. (2011). Height Above the Nearest Drainage - a hydrologically relevant new terrain model. Journal of Hydrology, 404(1-2), 13-29.",
        "Goodchild, M. F. (2007). Citizens as sensors: the world of volunteered geography. GeoJournal, 69, 211-221.",
        "Haklay, M. (2010). How good is volunteered geographical information? A comparative study of OpenStreetMap and Ordnance Survey datasets. Environment and Planning B, 37(5), 849-868.",
        "Tellman, B., et al. (2021). Satellite imaging reveals increased proportion of population exposed to floods. Nature, 596, 80-86.",
        "World Bank (2022). People in harm's way: flood exposure and poverty in 189 countries. Policy Research Working Paper.",
        "US Army Corps of Engineers. HEC-RAS river analysis system documentation. https://www.hec.usace.army.mil",
        "European Commission Joint Research Centre. LISFLOOD hydrological modelling platform. https://ec.europa.eu/jrc",
        "Google Research. Flood Hub forecasting service and coverage. https://sites.research.google/floods",
        "mySociety. FixMyStreet civic reporting platform. https://www.fixmystreet.com",
        "FastAPI. Documentation for path operations, Pydantic models and dependency injection. https://fastapi.tiangolo.com",
        "Google. Gemini API documentation for text generation and safety guidance. https://ai.google.dev/gemini-api/docs",
        "King, G., and Zeng, L. (2001). Logistic regression in rare events data. Political Analysis, 9(2), 137-163.",
        "Platt, J. (1999). Probabilistic outputs for support vector machines and comparisons to regularized likelihood methods. Advances in Large Margin Classifiers, 61-74.",
        "Hosmer, D. W., Lemeshow, S., and Sturdivant, R. X. (2013). Applied Logistic Regression, 3rd edition. Wiley.",
        "Saito, T., and Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. PLoS ONE, 10(3), e0118432.",
        "React. Documentation for hooks, state and component composition. https://react.dev",
        "MapLibre contributors and OpenStreetMap contributors. Basemap styles and attribution requirements.",
        "Madhya Pradesh Metro Rail Corporation. Indore Metro project information and phase updates. https://www.mpmetrorail.com",
    ]),
]
