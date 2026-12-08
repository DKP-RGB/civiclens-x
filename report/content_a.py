# -*- coding: utf-8 -*-
"""Report content: abstract and Chapters 1-3."""

ABSTRACT = (
    "CivicLens is a predictive urban intelligence platform built exclusively for Indore, Madhya "
    "Pradesh. Indian cities generate a large volume of civic data, yet complaints about waterlogging, "
    "potholes and blocked drains are usually handled one at a time and only after damage has occurred. "
    "Citizens cannot see what may happen next, and officials cannot easily compare a complaint with the "
    "terrain, drainage and rainfall around it. CivicLens connects these fragments in one working system. "
    "A 250 m grid of 1,887 cells is built over the Indore boundary and enriched with open land-use data "
    "from OpenStreetMap, elevation from the Copernicus DEM and live rainfall from Open-Meteo. Three "
    "supervised prediction heads - waterlogging, road damage and water-contact contamination exposure - "
    "are trained on 316 simulated incident records with a stratified 70/15/15 split, standardised L2 "
    "logistic regression, balanced class weights and an intercept prior correction. Held-out ROC-AUC is "
    "0.655 for waterlogging, 0.614 for road damage and 0.641 for the weak-proxy contamination head; every "
    "figure describes the simulated dataset only. A deterministic terrain-wetness screen, "
    "hydro-screening-0.2, remains as a second, uncalibrated artefact. Two role-based portals sit on top: a "
    "citizen portal for reporting issues with photos and map points and for tracking them, and an "
    "authority portal whose prediction map switches between the three heads, toggles roads and waterlines, "
    "and asks Gemini to explain a selected cell using only the computed model facts. The system is "
    "implemented with React, TypeScript, MapLibre and FastAPI over SQLite. It runs on free, keyless "
    "services apart from Gemini and labels every number as verified, derived, simulated or modelled. All "
    "44 backend tests pass. The models rank cells for inspection; they are not validated flood or pavement "
    "forecasts, and this report states that limitation openly."
)

BLOCKS_A = [
    ("chapter", "CHAPTER 1: INTRODUCTION"),

    ("h2", "1.1 Background & Overview of the Domain"),
    ("p",
     "India is urbanising faster than its civic systems can adapt. More than one third of the population "
     "now lives in towns and cities, and the share is still rising. As built-up area expands, natural "
     "drainage lines are covered, ponds are filled and surfaces that once absorbed rain become impervious. "
     "The result is familiar in almost every Indian city: short, intense monsoon spells produce localised "
     "waterlogging, standing water damages asphalt, and repeated repairs fail in the same places. The "
     "damage is visible, expensive and unevenly distributed, which makes it a natural subject for "
     "spatial analysis."),
    ("p",
     "Indore is a useful place to study this problem. It is the largest city in Madhya Pradesh by "
     "population, with about 3.3 million people in the district at the 2011 Census, and it sits on the "
     "Malwa plateau at roughly 550 m above sea level. The city receives most of its annual rainfall of "
     "about 900-1,000 mm between June and September. It has expanded rapidly along the AB Road corridor, "
     "the Ring Road and the new metro line, mixing dense older wards with fast-growing peripheral "
     "colonies. Indore is also a city that invests in civic information: it has repeatedly ranked among "
     "the cleanest cities in the Swachh Survekshan survey and operates an active municipal presence "
     "online. A platform that turns open data into a forward-looking view therefore has both a real "
     "problem to address and a realistic chance of being used."),
    ("p",
     "Three changes make such a platform feasible for a student project in 2026. First, the raw data are "
     "now open. OpenStreetMap provides roads, buildings, land use, waterways and construction sites under "
     "the Open Database Licence. The Copernicus DEM provides global elevation at 30 m resolution. "
     "Open-Meteo exposes rainfall observations and forecasts through a keyless API. Second, the browser "
     "can render a full GIS experience without a licence: MapLibre GL JS draws vector tiles, and "
     "OpenFreeMap serves a free basemap. Third, the tooling is mature. React, TypeScript, FastAPI and "
     "SQLite allow a single developer to build a tested, documented system in a semester."),
    ("p",
     "This project defines predictive urban intelligence as the combination of four things: a spatial "
     "unit of analysis, an evidence base attached to that unit, a transparent model that turns evidence "
     "into a forward-looking signal, and a workflow that lets people act on the signal and report back. "
     "A map alone is not intelligence. A complaint list alone is not intelligence. CivicLens is designed "
     "around the loop that connects them, for one city only, with the provenance of every number made "
     "explicit."),

    ("h2", "1.2 Problem Statement"),
    ("p",
     "Municipal work on waterlogging and road damage is overwhelmingly reactive. A citizen notices a "
     "problem, files a complaint, waits for an inspection and hopes for a repair. By the time the "
     "complaint is closed, the next monsoon has often reopened the same defect. The cycle repeats because "
     "the underlying conditions - low ground, a blocked drain, a missing outfall, heavy upstream runoff - "
     "are never analysed together with the complaint itself."),
    ("p",
     "The information needed to break that cycle already exists, but it is fragmented across formats and "
     "owners. Rainfall sits with the meteorological department, elevation in a raster file, land use in a "
     "volunteered geographic database, complaints in a municipal register, and institutional knowledge in "
     "the heads of field staff. None of these sources is organised around a common spatial unit, so they "
     "cannot be compared. A complaint at a given coordinate cannot be joined to the slope of the ground, "
     "the share of built-up surface, the distance to the nearest drain or the rain expected in the next "
     "six hours."),
    ("p",
     "Citizens are left with a second problem: opacity. A reference number and a status label do not tell "
     "a resident why a location is vulnerable or what the city intends to do about it. Authorities face "
     "the mirror image: dashboards that show counts but not causes, and maps that show history but not "
     "risk. Commercial flood platforms are typically built for river basins and insurance portfolios, "
     "not for a 250 m ward-level work list, and they are priced accordingly."),
    ("p",
     "The problem addressed by this project can therefore be stated precisely. There is no open, "
     "Indore-specific system that (a) organises terrain, land-use and rainfall evidence on a common grid, "
     "(b) produces an explainable forward-looking susceptibility signal at street scale, and (c) connects "
     "that signal to a citizen reporting loop and an authority action loop. CivicLens is an attempt to "
     "build that system, and to be explicit about what its model can and cannot prove."),

    ("h2", "1.3 Objectives of the Integrated Skill Project"),
    ("p", "The project has seven objectives, each of which is demonstrated in the working system rather than described only on paper."),
    ("numbers", [
        "Build an Indore-only spatial frame: a 250 m grid of 1,887 cells clipped to the city, grouped into 20 localities, used by every layer of the platform.",
        "Create a provenance-first evidence base from open data: OpenStreetMap land use and waterways, Copernicus elevation, Open-Meteo rainfall, Wikimedia Commons photographs and sourced city works.",
        "Train three supervised prediction heads - waterlogging, road damage and water-contact contamination exposure - and replace hand-tuned weights with coefficients estimated from the recorded incident history.",
        "Serve the trained surfaces on a simple map that switches target, toggles roads and waterlines, and explains any cell with Gemini grounded on the computed facts.",
        "Deliver a citizen portal for viewing risk, reporting an issue with a photo and a map point, tracking complaint status and understanding locality-level risk in plain language.",
        "Deliver an authority portal with the prediction map, an intelligence dashboard, a scenario explorer, infrastructure view, what-if simulator, preventive action centre and complaint management.",
        "Verify the system with automated tests and manual browser checks, document every data source and limitation, and never present simulated-label metrics as a measured Indore accuracy.",
    ]),
    ("p",
     "Success was defined in functional terms rather than in model accuracy. The system succeeds if a new "
     "user can open the landing page, choose a role, see a live prediction map that agrees with the API, "
     "file a complaint that appears in the authority queue with a timeline, change its status, and see that "
     "change in the citizen view - all without a login or a paid map key. A second success criterion is "
     "honesty: every screen must distinguish verified records, public datasets, simulated data and model "
     "output, and every metric must say that it describes simulated labels."),

    ("h2", "1.4 Scope and Limitations of the Project"),
    ("p",
     "The scope is deliberately narrow. CivicLens covers the Indore municipal boundary and nothing else. "
     "Any report whose map point falls outside the study boundary is rejected with a clear message. The "
     "platform addresses two related classes of urban distress - waterlogging and road or drainage "
     "defects - because they share the same spatial drivers and the same citizen audience. It provides "
     "two roles, citizen and authority, selected from a landing page. It is a demonstration system, not a "
     "production municipal service: there is no real authentication, no integration with an official "
     "grievance database and no live sensor feed."),
    ("table",
     "Table 1.1: Scope boundaries of CivicLens",
     ["Dimension", "In scope", "Out of scope"],
     [
         ["Geography", "Indore municipal boundary and its 250 m grid", "Other cities, districts or states"],
         ["Hazards", "Waterlogging, potholes, drainage, road damage, garbage", "Fire, air quality, crime, structural collapse"],
         ["Users", "Citizen and authority demo roles", "Real identity, SSO or role-based access control"],
         ["Data", "OpenStreetMap, Copernicus DEM, Open-Meteo, Wikimedia Commons", "Municipal SCADA, CCTV, IoT water-level sensors"],
         ["Modelling", "Three trained logistic heads (simulated labels) plus a deterministic terrain screen", "Validated prediction of real Indore outcomes"],
         ["Deployment", "Local development, SQLite, static frontend build", "Multi-tenant cloud, high availability, disaster recovery"],
     ],
     [1.25, 2.7, 2.55]),
    ("p",
     "The limitations follow from the scope and are stated wherever the system presents a number."),
    ("bullets", [
        "The three prediction heads are trained, but their labels are simulated incident records. Held-out metrics describe a seeded 70/15/15 split of that dataset, not real Indore outcomes; no open, verified, address-level waterlogging or pavement inventory exists to fit or score against.",
        "The contamination head has no water-quality samples at all. It is a weak proxy that treats waterlogging, drainage and garbage reports as a contamination-pressure signal and must be read as exposure screening, not a laboratory result.",
        "Probabilities are calibrated to the simulated prevalence and risk levels are relative bands within the 1,887 cells (top 3% critical, next 12% high, next 25% moderate). They rank cells against each other; they are not absolute flood or pavement probabilities.",
        "OpenStreetMap coverage is uneven. Only 906 of 1,887 cells (48%) contain any mapped land use, and 868 (46%) contain mapped built-up area. Unmapped cells fall back to a simulated land-use proxy, and the API reports the count of measured cells with every response.",
        "The Copernicus DEM is a 30 m surface model resampled to 250 m cells. It cannot resolve a drain, a culvert or a single low-lying plot. Terrain wetness is therefore a neighbourhood indicator, not a parcel-level diagnosis.",
        "Rainfall is taken from a gridded weather service, not from rain gauges inside Indore. Live rainfall is displayed beside the trained surface but is not yet an input to it; the heads are static susceptibility models.",
        "Photographs returned near a complaint are real, licensed Wikimedia Commons images of Indore, but they are nearby illustrations, not a verified record of the specific defect.",
        "The demo has no authentication, stores data in a local SQLite file and does not encrypt the database. It must not be used for real personal data in its current form.",
        "The interface is English-only and optimised for a desktop browser, with responsive layouts for tablet and mobile but no native application.",
        "Gemini is the only paid or keyed dependency. It receives a compact JSON context of computed facts, and a deterministic rule-based explanation is used whenever the key is missing or the service is unavailable.",
    ]),

    ("h2", "1.5 Industry / Real-World Relevance & Skill Alignment"),
    ("p",
     "CivicLens sits at the intersection of three growing areas of practice: urban digital governance, "
     "geospatial data engineering, and full-stack product development. The Smart Cities Mission and the "
     "National Urban Digital Mission have pushed Indian municipal bodies toward integrated command "
     "centres and data dashboards, but the scarce skill is not installing a dashboard. It is building a "
     "defensible data pipeline and a model that a ward officer can question, explain and act on. That is "
     "the skill this project practises."),
    ("p",
     "The technical work maps directly to industry roles. The ingestion layer exercises API clients, "
     "caching, retries, rate limits, licensing and audit trails - the daily work of a data engineer. The "
     "grid and terrain pipeline exercises spatial joins, raster concepts, flow accumulation and "
     "normalisation - the core of a GIS analyst's toolkit. The trained heads exercise feature design, "
     "logistic regression, class weighting, calibration, threshold selection and model cards - the honest "
     "end of applied machine learning, where a model fitted on simulated labels is labelled as such. The "
     "explanation layer adds prompt grounding and deterministic fallbacks. The portals exercise React "
     "component design, state management, accessible colour, map interaction and charting - front-end "
     "engineering with a real user journey. The test suite, linting and documentation exercise the "
     "professional habits that separate a demo from maintainable software."),
    ("p",
     "There is also a civic and ethical dimension. A risk map can stigmatise a neighbourhood, justify "
     "spending or be read as a promise. The project therefore treats provenance as a product feature: the "
     "landing page, the guide, the map legend, the data-health page and the API all say which numbers are "
     "real, which are derived, which are simulated and which are model output. This is the kind of "
     "judgement that public-sector technology teams increasingly expect from graduates."),
    ("p",
     "Finally, the project demonstrates end-to-end ownership. One developer designed the schema, wrote the "
     "ingestion jobs, trained the three prediction heads, built 16 routes across two portals, captured "
     "screenshots, wrote 44 automated tests and produced this report. That breadth is the intended outcome "
     "of an Integrated Skill Project, and it is the strongest argument for the approach taken here."),

    ("h2", "1.6 Organization of the Report"),
    ("p",
     "Chapter 2 surveys municipal grievance systems, civic reporting platforms, flood forecasting "
     "services and urban flood susceptibility research, compares them on data needs, cost and Indore fit, "
     "and identifies the gap that CivicLens fills. Chapter 3 turns the problem into functional and "
     "non-functional requirements, specifies the hardware and software stack, and tests technical, "
     "economic, operational and legal feasibility."),
    ("p",
     "Chapter 4 presents the architecture, process flows, use-case and entity-relationship models, "
     "database schema and interface design. Chapter 5 explains the methodology, module implementation, "
     "algorithms and integration points. Chapter 6 reports the testing strategy, executed cases, "
     "screenshots and measured performance."),
    ("p",
     "Chapter 7 summarises the work, challenges and roadmap; Chapter 8 reflects on the learning outcomes. "
     "The appendix catalogues the API and commands, and the bibliography lists the sources and methods used."),

    ("chapter", "CHAPTER 2: LITERATURE SURVEY & EXISTING SYSTEM ANALYSIS"),

    ("h2", "2.1 Review of Existing Solutions / Case Studies"),
    ("p",
     "Five families of systems are relevant to CivicLens. Each solves part of the problem well, and each "
     "leaves a specific gap when applied to street-level waterlogging in Indore."),
    ("p",
     "Municipal grievance redressal systems. Most Indian urban local bodies operate a complaint register, "
     "often exposed through a web form or a mobile app and backed by a toll-free number. Indore Municipal "
     "Corporation publishes contact channels and service information, and the Swachhata app supports "
     "garbage-related complaints nationally. These systems are strong at transaction management: a "
     "complaint gets a number, a department and a status. They are weak at analysis. The complaint is "
     "rarely joined to terrain, drainage or rainfall, the map is often a location pin without context, and "
     "the citizen sees a status change rather than an explanation. The data generated is valuable but "
     "remains transactional."),
    ("p",
     "Civic reporting platforms. FixMyStreet, launched by mySociety in the United Kingdom in 2007, and "
     "SeeClickFix, launched in the United States in 2008, established the modern pattern: a citizen drops "
     "a pin, writes a report, and the platform routes it to the responsible authority while publishing it "
     "for the community. Both are mature, open in places, and effective at civic engagement. Neither "
     "attempts a forward-looking environmental model, and neither is configured for Indore's boundary, "
     "departments or data sources. Their value to this project is the interaction design, not the "
     "analytics."),
    ("p",
     "Flood forecasting and hydraulic modelling. Google Flood Hub uses machine learning to forecast "
     "riverine flooding and expanded its coverage to India in 2023. It is a remarkable service at basin "
     "scale, but its unit of analysis is a river reach, not a 250 m urban cell, and it does not answer "
     "which ward lane will pond first. HEC-RAS and HEC-HMS, developed by the US Army Corps of Engineers, "
     "and LISFLOOD, developed by the European Commission's Joint Research Centre, are the standard tools "
     "for hydraulic and hydrological simulation. They can be accurate, but they require cross-sections, "
     "roughness coefficients, drain networks, boundary conditions and expert calibration. That level of "
     "input does not exist openly for an Indian ward, and the skill and licence threshold is high."),
    ("p",
     "Urban flood susceptibility research. A large literature derives flood susceptibility from "
     "conditioning factors - elevation, slope, curvature, flow accumulation, Topographic Wetness Index, "
     "land use, soil, drainage density and rainfall - using analytical hierarchy process, frequency ratio, "
     "logistic regression, random forest or support vector machines. The methods are well established, "
     "but they depend on a flood inventory: a set of verified locations that flooded. Where such an "
     "inventory exists, supervised models can report meaningful accuracy. Where it does not, reported "
     "accuracy belongs to a different city, a different period or a different definition of flooding. "
     "This is the central methodological constraint for Indore."),
    ("p",
     "Dashboards and digital twins. ArcGIS Dashboards, Tableau and commercial digital-twin platforms can "
     "display layers, filter by ward and drill into records. They are excellent presentation tools, but "
     "they generally stop at visualisation. The citizen loop and the action loop remain outside the "
     "product, and licences can dominate a municipal budget. Open data portals such as Bhuvan, maintained "
     "by ISRO, and OpenStreetMap itself provide the raw layers but not the workflow."),
    ("p",
     "Two technical foundations deserve separate mention because CivicLens uses them directly. The D8 "
     "algorithm, published by O'Callaghan and Mark in 1984, assigns each cell to its steepest downhill "
     "neighbour and accumulates upstream area. The Topographic Wetness Index, published by Beven and "
     "Kirkby in 1979, combines upslope area with slope as ln(a / tan beta) and has become a standard "
     "descriptor of where water tends to collect. Both are deterministic, published and explainable, "
     "which is exactly why they are appropriate when labelled training data are absent."),

    ("h2", "2.2 Comparative Analysis of Current Approaches"),
    ("p",
     "Table 2.1 compares the five families on the criteria that matter for this project: the data they "
     "require, whether they produce a forward-looking signal, whether they close the citizen loop, their "
     "cost and licence position, and how well they fit an Indore-only deployment."),
    ("table",
     "Table 2.1: Comparative analysis of existing approaches",
     ["Approach", "Data requirement", "Forward view", "Citizen loop", "Cost", "Indore fit"],
     [
         ["Municipal grievance portal", "Complaint records, department master", "None", "Partial (status only)", "Existing budget", "High for transactions, low for analysis"],
         ["Civic reporting platform (FixMyStreet, SeeClickFix)", "Reports, authority routing", "None", "Strong", "Open source or hosted fee", "Interaction model only"],
         ["Riverine flood forecasting (Flood Hub)", "Satellite rainfall, river gauges, DEM", "Yes, basin scale", "Weak", "Free service", "Too coarse for ward lanes"],
         ["Hydraulic modelling (HEC-RAS, LISFLOOD)", "Cross-sections, drains, roughness, calibration", "Yes, high fidelity", "None", "Free software, costly expertise", "Data not available openly"],
         ["Supervised susceptibility mapping", "Verified flood inventory plus conditioning factors", "Yes, if trained", "None", "Research cost", "No Indore inventory"],
         ["Commercial dashboard / digital twin", "Any layered data", "Visualisation only", "Weak", "Licence heavy", "Cost and lock-in"],
         ["CivicLens (this project)", "OSM, Copernicus DEM, Open-Meteo, simulated incident labels", "Three trained heads, calibrated and banded", "Yes, two portals", "Zero licence, Gemini key optional", "Built for Indore"],
     ],
     [1.5, 1.45, 0.95, 0.95, 0.8, 1.1],
     8.5),

    ("h2", "2.3 Identified Gaps and Challenges"),
    ("p",
     "The comparison exposes six gaps that any Indore-specific system must confront."),
    ("bullets", [
        "Local specificity. National or global products are calibrated at a scale that cannot resolve an Indore ward. A district-level flood warning is not a work order for a blocked culvert.",
        "Label scarcity. There is no open, verified, geocoded inventory of Indore waterlogging events. Supervised learning without labels produces numbers that look precise and mean little.",
        "Opacity. Many deployed models are black boxes. A ward officer cannot ask why a location is red, and a citizen cannot challenge a score that affects service delivery.",
        "Static artefacts. Studies often end as a PDF map or a one-off raster. The risk surface does not update when it rains, and the complaint record does not update the map.",
        "Broken feedback loops. Reporting platforms collect data but do not feed analysis; analytical platforms produce maps but do not collect reports. The two halves rarely meet.",
        "Cost and licensing. Commercial GIS, high-resolution imagery and hydraulic software can exceed a municipal pilot budget before any staff time is counted.",
    ]),
    ("p",
     "Two further challenges are technical rather than institutional. First, open data are incomplete and "
     "inconsistent: OSM land use covers only about half the grid, and a missing polygon is not the same as "
     "an absence of buildings. Second, a screening model must be honest about uncertainty. A single number "
     "per cell invites over-reading, so the interface has to show the inputs, the model card and the "
     "measured-cell count alongside the colour."),

    ("h2", "2.4 Justification for the Proposed System"),
    ("p",
     "CivicLens responds to each gap with a deliberate design choice rather than a feature list."),
    ("table",
     "Table 2.2: Gap-to-design mapping",
     ["Identified gap", "Design response in CivicLens"],
     [
         ["Global or district-scale products", "A single study boundary and a 250 m grid built only for Indore, with out-of-boundary reports rejected."],
         ["No verified labels", "Three trained heads with an honest model card: metrics on a held-out split of simulated labels, calibrated to the simulated prevalence and shown as relative bands, with no real-world accuracy claim."],
         ["Black-box models", "A transparent logistic model with named features and coefficients, factor shares in the API, a model card and a grounded Gemini explanation."],
         ["Static maps and stale data", "Live Open-Meteo rainfall drives the surface on request; a five-minute cache limits load without freezing the view."],
         ["Separate reporting and analysis", "Complaints are linked to the same grid cell and locality as the model, and appear in both portals with a shared timeline."],
         ["Licensing cost", "OpenStreetMap, Copernicus DEM, Open-Meteo, Wikimedia Commons, OpenFreeMap, MapLibre and FastAPI, all free and keyless."],
     ],
     [2.1, 4.4]),
    ("p",
     "The justification is therefore not that CivicLens predicts floods better than an established "
     "service. It does not claim to. The justification is that it closes a specific operational loop, at a "
     "specific scale, with data that actually exist, and with a level of transparency that lets a "
     "non-specialist decide whether to trust a number. That combination is missing from the systems "
     "reviewed above, and it is the contribution this project can defend."),

    ("chapter", "CHAPTER 3: SYSTEM REQUIREMENTS & FEASIBILITY ANALYSIS"),

    ("h2", "3.1 Functional Requirements"),
    ("p",
     "Requirements were derived from the citizen and authority journeys, then grouped by actor. Each "
     "requirement is implemented in the current build and covered by at least one automated or manual "
     "check. Priority uses the MoSCoW convention: M = must, S = should, C = could."),
    ("table",
     "Table 3.1: Functional requirements",
     ["ID", "Requirement", "Actor", "Priority"],
     [
         ["FR-01", "Select a citizen or authority role from a single landing page without authentication.", "Both", "M"],
         ["FR-02", "Display a live Indore risk map with a colour legend, cell detail and hotspot ranking.", "Both", "M"],
         ["FR-03", "Show live temperature, condition and rainfall for Indore, with a clear offline fallback.", "Both", "M"],
         ["FR-04", "Report an issue with title, description, category, photo, map point and locality.", "Citizen", "M"],
         ["FR-05", "Reject a report whose map point lies outside the Indore study boundary.", "System", "M"],
         ["FR-06", "Assign each report to the nearest 250 m cell and to a locality automatically.", "System", "M"],
         ["FR-07", "List a citizen's complaints with status, category, priority and date.", "Citizen", "M"],
         ["FR-08", "Show a complaint detail page with a chronological event timeline.", "Both", "M"],
         ["FR-09", "Explain locality-level risk and give practical advice in plain language.", "Citizen", "S"],
         ["FR-10", "Show an authority intelligence dashboard with counts, trends and top hotspots.", "Authority", "M"],
         ["FR-11", "Provide a trained prediction map that switches between waterlogging, road damage and contamination.", "Authority", "M"],
         ["FR-12", "Provide a cell explorer filtered by locality, category and risk level.", "Authority", "S"],
         ["FR-13", "Show infrastructure context, including sourced city works and mapped construction.", "Authority", "S"],
         ["FR-14", "Provide a what-if simulator for 1 h, 3 h and 24 h rainfall.", "Authority", "M"],
         ["FR-15", "Generate a preventive action work list from the highest-risk cells and open complaints.", "Authority", "S"],
         ["FR-16", "Allow the authority to change complaint status and priority and add a note.", "Authority", "M"],
         ["FR-17", "Expose a data-health page with ingestion runs, coverage and model provenance.", "Authority", "S"],
         ["FR-18", "Expose a machine-readable metadata endpoint with model card and disclaimers.", "System", "M"],
         ["FR-19", "Train and version three prediction heads and expose held-out metrics and caveats.", "System", "M"],
         ["FR-20", "Explain a selected cell with a grounded LLM and a deterministic fallback.", "Both", "S"],
     ],
     [0.65, 4.1, 1.0, 0.75],
     9.5),
    ("p",
     "The complaint workflow is the core state machine. A report is created in submitted state, moves to "
     "under_review when triaged, then to inspection_scheduled, in_progress and resolved. A rejected state "
     "is available for duplicates or out-of-scope reports. Every transition appends an immutable event, so "
     "the citizen timeline and the authority audit trail are the same record. Department routing is derived "
     "from the category: waterlogging and drainage go to the drainage wing, potholes and road damage to "
     "the roads wing, and garbage to the sanitation wing."),

    ("h2", "3.2 Non-Functional Requirements"),
    ("p",
     "Non-functional requirements were set for a demonstration deployment on a single laptop, with enough "
     "headroom to show that the design would scale beyond it."),
    ("table",
     "Table 3.2: Non-functional requirements and verification",
     ["ID", "Quality", "Target", "How it is verified"],
     [
         ["NFR-01", "Performance", "Risk surface for 1,887 cells in under 500 ms; cached live weather under 150 ms.", "Timed requests against the running API (Chapter 6)."],
         ["NFR-02", "Responsiveness", "Usable at 360 px, 768 px and 1,440 px widths.", "Manual browser checks and responsive screenshots."],
         ["NFR-03", "Availability", "Landing and dashboard remain readable if the API is offline.", "Bundled scorer fallback and explicit status badges."],
         ["NFR-04", "Reliability", "One failing external service must not blank a page.", "Independent fetches with per-source error states."],
         ["NFR-05", "Security", "Validate all input; no secrets in the repository; no real personal data.", "Pydantic schemas, boundary checks, .gitignore, code review."],
         ["NFR-06", "Maintainability", "Typed Python and TypeScript; lint clean; modular services.", "ruff, oxlint, TypeScript build, module boundaries."],
         ["NFR-07", "Testability", "Core model and workflow covered by automated tests.", "44 pytest tests across seven files."],
         ["NFR-08", "Accessibility", "Colour is never the only carrier of meaning; contrast checked manually.", "Legend labels, text statuses, focus states."],
         ["NFR-09", "Portability", "Runs on Windows, Linux or macOS with Python 3.12 and Node 20+.", "Documented setup; no OS-specific runtime dependency."],
         ["NFR-10", "Transparency", "Every model response carries a model card and provenance flags.", "API inspection and data-health page."],
     ],
     [0.7, 1.1, 2.7, 2.0],
     9),

    ("h2", "3.3 Hardware & Software Specifications"),
    ("p",
     "The system is intentionally lightweight. All development and demonstration were performed on a "
     "single Windows laptop; no GPU, paid service or cloud account is required."),
    ("table",
     "Table 3.3: Hardware specification",
     ["Component", "Minimum", "Used for this project"],
     [
         ["Processor", "Dual-core x86-64", "Intel/AMD x86-64 laptop"],
         ["Memory", "8 GB", "16 GB"],
         ["Storage", "2 GB free", "Approx. 1.2 GB including virtual environment and node_modules"],
         ["Display", "1,280 x 720", "1,440 x 1,000 screenshot viewport"],
         ["Network", "Required for live weather, photos and basemap", "Broadband; offline fallback tested"],
         ["GPU", "Not required", "Browser software rendering"],
     ],
     [1.4, 2.4, 2.7]),
    ("table",
     "Table 3.4: Software stack",
     ["Layer", "Technology", "Purpose"],
     [
         ["Frontend", "React 19, TypeScript, Vite 8", "Component model, type safety, fast build"],
         ["Styling", "Tailwind CSS 3.4, shadcn-style primitives", "Design tokens and accessible components"],
         ["Mapping", "MapLibre GL JS 6, OpenFreeMap styles", "Vector basemap and risk grid rendering"],
         ["Charts", "Recharts 3", "Rainfall, trend and distribution charts"],
         ["Icons", "Lucide React", "Consistent iconography"],
         ["Backend", "FastAPI, Pydantic v2, Uvicorn", "Typed REST API and validation"],
         ["Data access", "SQLAlchemy 2, SQLite", "ORM and local persistence"],
         ["Testing", "pytest, httpx, ruff, oxlint", "Unit, integration and lint checks"],
         ["External data", "Open-Meteo, Copernicus DEM, Overpass, Commons", "Weather, terrain, land use, photographs"],
     ],
     [1.2, 2.7, 2.6]),
    ("p",
     "The choice of SQLite is deliberate. It requires no server, keeps the demonstration reproducible on "
     "any machine and is more than adequate for 1,887 cells and a few dozen complaints. The data-access "
     "layer is written through SQLAlchemy, so moving to PostgreSQL with PostGIS later is a configuration "
     "and migration exercise rather than a rewrite."),

    ("h2", "3.4 Feasibility Study"),
    ("p", "Technical feasibility. Every component is mature and documented. FastAPI and React are stable, MapLibre renders vector tiles without a licence, and the external services expose simple HTTP APIs. The only non-trivial algorithmic work is D8 flow accumulation, which is a few dozen lines over a 2,000-cell grid and runs in well under a second. The project therefore sits within the capability of a final-year student working alone, provided the scope stays fixed to one city and one model."),
    ("p", "Economic feasibility. The licence cost is zero. OpenStreetMap data are ODbL, the Copernicus DEM is free for civilian use, Open-Meteo's non-commercial tier is keyless, Wikimedia Commons images are individually licensed and attributed, OpenFreeMap serves free tiles and MapLibre is BSD licensed. The only costs are a laptop, electricity and internet access, all of which the student already has. A production municipal deployment would add hosting, staff training and a support contract, but the pilot itself is affordable."),
    ("p", "Operational feasibility. The two portals mirror how work already happens: citizens report, authorities triage. No new field device is required, and the interface uses familiar map and list patterns. The authority dashboard is designed around a work list, not a data science console, so a ward officer can use it without training in GIS. The main operational risk is data freshness; the system handles it with visible timestamps and a data-health page rather than pretending the data are live when they are not."),
    ("p", "Legal and ethical feasibility. The platform stores only the data a citizen chooses to submit, and the demo contains seed records with no real personal information. OpenStreetMap attribution is shown on the map and in the report, Commons photographers and licences are displayed with each image, and Open-Meteo is credited in the interface. The model card states that the index is unvalidated, which reduces the risk of a score being treated as an official flood determination. A production version would need a privacy notice, a retention policy and a grievance route for contested scores."),
    ("p", "Schedule feasibility. The work was delivered in six phases across the semester, from foundation to documentation. Each phase ended with a runnable system, which kept the project demonstrable even when an external service was unavailable. Chapter 5 records the plan and the outputs."),
]
