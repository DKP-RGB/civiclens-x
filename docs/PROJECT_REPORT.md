# Civic Lens

## A Predictive Urban Intelligence Platform for Indore

**Detailed Project Report**

---

| Field | Details |
| --- | --- |
| Project title | Civic Lens — Predictive Urban Intelligence for Indore |
| Submitted by | `<Student Name>` |
| Roll number | `<Roll Number>` |
| Course | `<B.Tech / BCA / MCA / M.Tech — branch>` |
| Semester / year | `<Semester>` |
| Academic session | `<2026–27>` |
| Project guide | `<Guide Name>` |
| Department | `<Department Name>` |
| College / institute | `<College Name>` |
| University | `<University Name>` |
| Repository | <https://github.com/DKP-RGB/civiclens-x> |
| Report date | 27 November 2026 |

> **How to use this document.** Everything below describes the actual implementation in the
> repository. Replace the placeholders above and in the certificate/declaration pages, insert
> your own screenshots where the report marks *Figure placeholder*, and adjust the formatting
> to your university's template. Technical claims are deliberately conservative: the report
> never claims a trained model or measured accuracy, because neither exists.

---

# Certificate

This is to certify that `<Student Name>`, bearing roll number `<Roll Number>`, has
satisfactorily completed the project entitled **"Civic Lens — A Predictive Urban
Intelligence Platform for Indore"** under my supervision, in partial fulfilment of the
requirements for the award of the degree of `<Degree>` in `<Branch>` from `<University>`
during the academic session `<2026–27>`.

The work embodied in this report is original and has been carried out by the candidate. It
has not been submitted elsewhere for the award of any other degree or diploma.

<br>

| | |
| --- | --- |
| **Project Guide** | **Head of Department** |
| `<Guide Name>` | `<HOD Name>` |
| Signature: ____________ | Signature: ____________ |
| Date: ____________ | Date: ____________ |

**External Examiner:** ____________________  **Date:** ____________

---

# Declaration

I hereby declare that the project report entitled **"Civic Lens — A Predictive Urban
Intelligence Platform for Indore"** is a record of my own work carried out under the
guidance of `<Guide Name>`. All sources of data, code libraries, public datasets and
photographs used are acknowledged in the References and Attribution sections. This report
has not been submitted, in whole or in part, to any other university or institute for the
award of any degree or diploma.

Place: `<City>`
Date: `<Date>`

**`<Student Name>`**
`<Roll Number>`

---

# Acknowledgement

I sincerely thank my project guide, `<Guide Name>`, for the continuous guidance, technical
review and honest feedback that shaped this project. I am grateful to the Department of
`<Department>` and `<College Name>` for providing the laboratory facilities and academic
environment needed to complete the work.

I also acknowledge the maintainers of the open datasets and tools that make this project
possible: OpenStreetMap contributors, Open-Meteo, Copernicus DEM, Wikimedia Commons,
OpenFreeMap, FastAPI, React, MapLibre and the wider open-source community. Their work is
used under the licences listed in the References section.

Finally, I thank my family and friends for their encouragement throughout the project.

**`<Student Name>`**

---

# Abstract

Indian cities generate a large volume of civic information every day, but that information
is fragmented. Citizens report potholes and waterlogging on social media or through
helplines; municipal departments maintain separate work orders; weather and terrain data sit
in scientific archives; and construction updates appear in news reports. None of these
sources is joined to the others, so a citizen cannot see why a road floods every monsoon and
an engineer cannot easily prioritise the next drain repair.

**Civic Lens** is a two-portal, Indore-only prototype that joins these fragments into one
transparent workflow. The citizen portal lets a resident report an issue with a photograph,
category and map location, follow the complaint through a five-stage lifecycle, and see the
relative risk of their locality. The authority portal provides a city-wide risk overview, a
future risk map, a per-cell explanation explorer, an infrastructure view, a rainfall
what-if simulator, a preventive action queue and complaint management.

The system is built as a React + TypeScript single-page application with MapLibre maps and
Recharts charts, backed by a FastAPI + SQLAlchemy service on SQLite. It uses only free,
keyless services. Real inputs include the OpenStreetMap city boundary and road/waterway
network, the Copernicus DEM, OSM land-use polygons, live Open-Meteo weather, Wikimedia
Commons photographs and sourced city-project dates. The city is divided into **1,887 grid
cells of 250 m**, grouped into **20 localities**.

Two scoring components are deliberately kept separate. The older screens use an
**illustrative logistic scorer** built to make the interface testable. The live city layer
uses **`hydro-screening-0.2`**, a physically based terrain-wetness screening index that
combines a D8 flow-accumulation topographic wetness index (TWI) computed from the real DEM
with OSM built-up share, waterway proximity, road density and a live rainfall nowcast. Both
are labelled as model output. Neither is a trained machine-learning model, because no
verified, open Indore waterlogging label set exists; the report therefore makes **no
accuracy claim**. Instead of inventing metrics, the project documents exactly what is real,
what is derived, what is simulated and what remains future work.

**Keywords:** urban intelligence, waterlogging, GIS, topographic wetness index, OpenStreetMap,
Open-Meteo, civic complaints, FastAPI, React, MapLibre, Indore.

---

# Table of Contents

1. [Introduction](#1-introduction)
2. [Problem Statement and Objectives](#2-problem-statement-and-objectives)
3. [Background and Literature](#3-background-and-literature)
4. [System Analysis](#4-system-analysis)
5. [Requirements Specification](#5-requirements-specification)
6. [System Design and Architecture](#6-system-design-and-architecture)
7. [Data Sources and Provenance](#7-data-sources-and-provenance)
8. [Data Pipeline and Datasets](#8-data-pipeline-and-datasets)
9. [Database Design](#9-database-design)
10. [Predictive Models](#10-predictive-models)
11. [API Design](#11-api-design)
12. [Frontend Design and Implementation](#12-frontend-design-and-implementation)
13. [Complaint Management Lifecycle](#13-complaint-management-lifecycle)
14. [Implementation and Deployment](#14-implementation-and-deployment)
15. [Testing and Validation](#15-testing-and-validation)
16. [Results and Discussion](#16-results-and-discussion)
17. [Limitations](#17-limitations)
18. [Future Work](#18-future-work)
19. [Conclusion](#19-conclusion)
20. [References](#20-references)
21. [Appendices](#21-appendices)

---

# 1. Introduction

## 1.1 Overview

Civic Lens is a predictive urban intelligence prototype for **Indore, Madhya Pradesh**. It
has two audiences and therefore two portals:

- **Citizens** report civic problems, track their resolution and understand local risk.
- **Authorities** see the city as a grid of risk, inspect why a location scores high, test
  rainfall scenarios, plan preventive work and manage complaints.

The project is intentionally restricted to Indore. Every dataset, grid cell, locality and
photograph belongs to the city; the application rejects or ignores locations outside the
study boundary. This keeps the work verifiable and avoids the common student-project mistake
of claiming national coverage from a single-city prototype.

## 1.2 Background

Indore is one of India's largest cities and has repeatedly ranked highly in national
cleanliness surveys. It is also a rapidly growing city with a dense core, expanding suburbs,
a metro network under phased construction and a monsoon season that exposes drainage
bottlenecks. Urban waterlogging is rarely caused by rainfall alone. It results from the
interaction of:

- low-lying terrain and natural drainage lines;
- the share of built-up, impervious surface;
- the capacity and condition of stormwater drains;
- the intensity and duration of rainfall;
- the accumulation of waste in drains; and
- historical patterns of repeated flooding.

A useful civic system must connect these factors to the complaints citizens actually file.
Civic Lens is an attempt to build that connection with open data and transparent methods,
rather than a black-box model trained on invented labels.

## 1.3 Motivation

The motivation came from three observations:

1. **Citizen reports are rich but isolated.** A photograph of a flooded road contains
   location and time information, but it is rarely joined to terrain or rainfall data.
2. **Dashboards often hide their assumptions.** Many "smart city" demos show confident
   percentages without explaining the formula, the data source or the uncertainty. That is
   misleading in a domain where decisions affect public safety.
3. **Open data is now sufficient for honest screening.** OpenStreetMap, Copernicus DEM and
   Open-Meteo provide enough real information to build a physically meaningful screening
   index, even when labelled flood records are unavailable.

The project therefore optimises for **transparency over impressive-looking numbers**.

## 1.4 The study area

| Attribute | Value |
| --- | --- |
| City | Indore, Madhya Pradesh, India |
| Boundary source | OpenStreetMap relation `16636427` (ODbL 1.0) |
| Analysis grid | 250 m × 250 m cells |
| Total cells | 1,887 |
| Localities | 20 |
| Terrain | Copernicus DEM GLO-90, sampled via Open-Meteo |
| Coordinate reference | WGS 84 (EPSG:4326) |
| Time zone | India Standard Time, fixed UTC+05:30 |

The 20 localities used for grouping are: Rajwada, Palasia, Vijay Nagar, Bhawarkuan, Sudama
Nagar, Annapurna Road, Khajrana, Nanda Nagar, Malharganj, Juni Indore, Scheme 78, Silicon
City, Airport Road, MR-10, Mhow Naka, Vallabh Nagar, Tilak Nagar, Pipliyahana, Bengali
Square and Bicholi Mardana.

## 1.5 Contributions

The project makes the following concrete contributions:

1. A **reproducible geospatial pipeline** that converts an OSM boundary into a 250 m grid
   with elevation, slope, road density, waterway distance and land-use shares.
2. A **two-portal civic workflow** with real complaint persistence, a five-stage status
   model, department routing and a timeline.
3. A **physically based screening index** that uses D8 flow accumulation and TWI on the real
   DEM, combined with live rainfall.
4. A **live city page** that shows current weather, a 24-hour rain forecast, the risk
   surface, sourced construction projects and licensed photographs.
5. A **provenance layer** that labels every number as verified public data, derived data,
   simulated data or model output.
6. An **honest evaluation**: 36 automated backend tests, a passing production build and
   documented manual verification, with no fabricated accuracy metrics.

## 1.6 Organisation of the report

Chapter 2 defines the problem and objectives. Chapters 3–5 cover background, system analysis
and requirements. Chapters 6–9 describe architecture, data, pipeline and database. Chapter
10 explains both scoring models in detail. Chapters 11–14 cover the API, frontend,
complaint lifecycle and deployment. Chapters 15–16 present testing and results. Chapters
17–19 discuss limitations, future work and conclusions.

---

# 2. Problem Statement and Objectives

## 2.1 Problem statement

> Indore's civic data is fragmented across citizen reports, municipal work orders, weather
> feeds, terrain maps and news updates. There is no single, transparent system that (a) lets
> a citizen report and follow an issue, (b) shows which 250 m cells are physically prone to
> waterlogging under current rainfall, and (c) explains the factors behind each score
> without pretending to have a trained model where none exists.

## 2.2 Research questions

1. Can open, keyless data sources support a useful city-scale waterlogging screening index?
2. How can a civic reporting workflow be joined to a geospatial risk surface without
   overstating model confidence?
3. What is the minimum architecture needed to demonstrate the idea credibly in a college
   project, while leaving a clean path to a trained model later?

## 2.3 Objectives

| ID | Objective | Status |
| --- | --- | --- |
| O1 | Build a reproducible 250 m analysis grid for Indore from OSM and DEM data | Achieved |
| O2 | Implement a citizen portal for reporting, tracking and locality risk | Achieved |
| O3 | Implement an authority portal for risk, explanation, simulation and complaints | Achieved |
| O4 | Persist complaints and timeline events in a real database with an API | Achieved |
| O5 | Ingest real weather, land-use and construction data with provenance | Achieved |
| O6 | Implement a physically based screening index using TWI and live rainfall | Achieved |
| O7 | Expose live city data (weather, risk, photos, works) in a graphics-first page | Achieved |
| O8 | Label real, derived, simulated and model-output data everywhere | Achieved |
| O9 | Test the backend and verify the frontend build and key pages | Achieved |
| O10 | Train and validate a supervised model on verified Indore labels | **Not achieved — data unavailable** |

Objective O10 is reported honestly as blocked. Training on the 316 synthetic incidents would
produce meaningless metrics, so the project does not do it. This decision is discussed in
Chapter 10.

## 2.4 Scope

**In scope**

- Indore city boundary only.
- 250 m grid analysis.
- Waterlogging and road-deterioration risk categories.
- Citizen reporting with photo, category, description and map location.
- Complaint lifecycle and authority management.
- Live weather, terrain-wetness screening, sourced works and licensed photos.
- Local development and optional Docker deployment.

**Out of scope**

- Real authentication, user accounts or role-based access control.
- Integration with live Indore Municipal Corporation (IMC) systems.
- Real-time sensor telemetry or CCTV analytics.
- Trained ML with verified accuracy.
- Native mobile applications.
- Any city other than Indore.
- Legal or operational use of the risk scores.

## 2.5 Expected outcomes

A working, demonstrable prototype that a citizen can use to file and follow a complaint, an
authority user can use to inspect risk and plan action, and an examiner can audit for data
provenance and methodological honesty.

---

# 3. Background and Literature

## 3.1 Urban waterlogging

Urban waterlogging occurs when rainfall intensity exceeds the capacity of drainage and
infiltration. Key controls are terrain slope, contributing upslope area, impervious cover,
drain condition and rainfall duration. In Indian cities, encroachment on natural drains and
solid-waste blockage are additional causes. A screening system therefore needs at least a
terrain term, a land-cover term, a drainage-proximity term and a rainfall term.

## 3.2 Terrain analysis: D8 and TWI

The **D8 algorithm** assigns each raster cell a flow direction toward its steepest
downslope neighbour among the eight surrounding cells. Flow accumulation counts how many
upslope cells drain into each cell. The **Topographic Wetness Index** is defined as:

```text
TWI = ln(a / tan β)
```

where `a` is the upslope contributing area per unit contour length and `β` is the local
slope angle. Higher TWI means flatter, lower, wetter ground with a large contributing area.
TWI is a standard descriptor in hydrology and terrain analysis; it is not a trained model.
Civic Lens computes it directly from the real DEM grid.

## 3.3 Screening models versus supervised learning

A supervised flood model needs labelled examples: locations and times where waterlogging was
independently verified. Such labels are scarce, proprietary or inconsistent for Indian
cities. Training on synthetic incidents would leak the generator's assumptions into the
"model" and produce circular metrics. A physically based screening index is the correct
intermediate step: it encodes domain knowledge, is inspectable and can later be calibrated
when labels become available.

## 3.4 Civic reporting platforms

Existing municipal helplines and portals accept complaints but rarely connect them to
terrain or weather. Civic technology projects often visualise complaints on a map but stop
at description. Civic Lens adds a risk surface and an explanation layer, while keeping the
complaint workflow as the primary citizen interaction.

## 3.5 Open geospatial data

- **OpenStreetMap (OSM)** provides the city boundary, roads, waterways and land-use polygons
  under the ODbL licence.
- **Copernicus DEM GLO-90** provides elevation; it is accessed through Open-Meteo's elevation
  API and used under CC-BY 4.0.
- **Open-Meteo** provides historical, forecast and live weather without an API key.
- **Wikimedia Commons** provides licensed photographs with author and licence metadata.

The project uses these sources precisely because they are free, keyless and citable.

---

# 4. System Analysis

## 4.1 Existing system and gaps

| Existing approach | Strength | Gap addressed by Civic Lens |
| --- | --- | --- |
| Municipal helpline / portal | Official complaint intake | No link to terrain, rainfall or cell-level risk |
| Social media reports | Fast, photographic | No structure, location normalisation or status tracking |
| Weather apps | Accurate rainfall | No street-level or cell-level interpretation |
| Smart-city dashboards | Attractive visuals | Often opaque, simulated or vendor-locked |
| Research flood models | Scientific rigour | Rarely usable by citizens or small teams |

## 4.2 Proposed system

A single web application with a role-selection landing page and two portals, backed by a
FastAPI service. The system:

1. normalises every report to a 250 m grid cell and a locality;
2. stores the complaint and its timeline in SQLite;
3. computes a risk surface from terrain, land use and live rainfall;
4. explains the contributing factors for any cell;
5. shows real city context (weather, works, photos) on a live page; and
6. labels the provenance of every data layer.

## 4.3 Feasibility study

### Technical feasibility

The stack is entirely open source and runs on a normal laptop. The heaviest computation —
D8 flow accumulation over 1,887 cells — is trivial and cached in memory. MapLibre renders
the grid in the browser. No GPU, paid API or cloud account is required.

### Economic feasibility

Zero recurring cost. All data sources are free and keyless. The only optional paid service
is a future Gemini key for natural-language explanations, and the system is designed to work
without it.

### Operational feasibility

The interface uses plain language and a guide page. A citizen needs only a category, a
description and a map pin. An authority user sees familiar concepts: risk, complaints,
departments and actions.

### Ethical and legal feasibility

- No personal data is required beyond an optional name and phone number in the demo.
- No authentication is claimed; the portals are role-selection demos.
- Photographs are attributed with author and licence.
- The system explicitly states that scores are not validated and must not drive real
  decisions.
- No proprietary or personal data is scraped.

## 4.4 Risk analysis

| Risk | Likelihood | Impact | Mitigation |
| --- | --- | --- | --- |
| Overpass API unavailable | High | Construction layer empty | Retry mirrors; treat empty response as failure; show "no sites stored yet" |
| Open-Meteo unavailable | Medium | No live weather | Cached last response; UI shows offline state |
| Commons has no local defect photos | Certain | Photos not defect-specific | Curated Indore street set, explicitly labelled city-wide |
| Misinterpretation of risk scores | Medium | Wrong decisions | Model card, disclaimers, "not validated" labels |
| No verified labels | Certain | No trained model | Physically based screening index; document the gap |
| Browser-only state in older screens | Medium | Data not shared | API-backed complaints for new flows; documented limitation |
| Basemap network failure | Medium | Blank map | Plain background fallback keeps the risk grid visible |

---

# 5. Requirements Specification

## 5.1 Functional requirements — citizen

| ID | Requirement |
| --- | --- |
| CF1 | Select the citizen portal from a role-selection landing page |
| CF2 | View a personalised dashboard with local risk and recent complaints |
| CF3 | Report an issue with category, title, description, address, map location and optional photo |
| CF4 | See the report geo-tagged to a grid cell and locality |
| CF5 | View all personal complaints with status and priority |
| CF6 | Open a complaint and see its full timeline |
| CF7 | View locality-level risk and contributing factors |
| CF8 | Read plain-language explanations of risk percentages and data labels |

## 5.2 Functional requirements — authority

| ID | Requirement |
| --- | --- |
| AF1 | View a city-wide risk overview with headline counts |
| AF2 | View a future risk map over the 250 m grid |
| AF3 | Explore any cell and see why it scores high or low |
| AF4 | View drainage and road asset context |
| AF5 | Run a rainfall what-if simulation |
| AF6 | View and prioritise preventive actions |
| AF7 | List, filter and search complaints |
| AF8 | Update complaint status, priority and notes |
| AF9 | View a live data-health page for ingestion runs |
| AF10 | View live weather, risk surface, works and photos on `/city` |

## 5.3 Non-functional requirements

| Category | Requirement |
| --- | --- |
| Usability | Plain-language labels; no unexplained acronyms |
| Performance | Grid surface responds in well under a second once loaded; live weather cached 5 minutes |
| Reliability | Graceful fallback when any external service fails |
| Portability | Runs on Windows, Linux or macOS with Python 3.12 and Node 20+ |
| Maintainability | Typed frontend, typed API schemas, modular services, lint and tests |
| Transparency | Every data layer labelled real / derived / simulated / model output |
| Accessibility | Keyboard-reachable controls, ARIA labels on maps, sufficient contrast |
| Security | No secrets committed; CORS restricted to configured origins |
| Scalability | SQLite for the demo; `DATABASE_URL` can point to PostgreSQL |

## 5.4 Hardware requirements

| Component | Minimum | Recommended |
| --- | --- | --- |
| CPU | Dual-core | Quad-core |
| RAM | 4 GB | 8 GB |
| Storage | 2 GB free | 5 GB free |
| Display | 1280 × 720 | 1920 × 1080 |
| Network | Required for live data and basemap | Broadband |

## 5.5 Software requirements

| Layer | Technology | Version |
| --- | --- | --- |
| Frontend framework | React | 19.3 |
| Build tool | Vite | 8.3 |
| Language | TypeScript | 7.0 |
| Styling | Tailwind CSS | 3.4.17 |
| Routing | React Router | 7.18 |
| Maps | MapLibre GL JS | 6.19 |
| Charts | Recharts | 3.11 |
| Icons | Lucide React | 1.77 |
| Backend framework | FastAPI | 0.115.6 |
| ASGI server | Uvicorn | 0.34.0 |
| ORM | SQLAlchemy | 2.0.36 |
| Validation | Pydantic | 2.10.4 |
| HTTP client | HTTPX | 0.28.1 |
| Database | SQLite | Bundled with Python |
| Python | CPython | 3.12.4 |
| Linting | Ruff (backend), Oxlint (frontend) | Current |
| Testing | pytest | Current |

---

# 6. System Design and Architecture

## 6.1 High-level architecture

```mermaid
flowchart LR
    subgraph Browser["Browser — React SPA"]
        L[Landing / role select] --> C[Citizen portal]
        L --> A[Authority portal]
        L --> P[Live city pulse]
        C --> M[MapLibre + Recharts]
        A --> M
        P --> M
    end

    subgraph API["FastAPI service"]
        R1[Complaints router]
        R2[Risk router]
        R3[Live / city / media routers]
        R4[Weather / ingestion routers]
        S1[Risk services]
        S2[Hydrology + susceptibility]
        S3[Commons + city services]
    end

    subgraph Data["Data layer"]
        DB[(SQLite)]
        J[Bundled JSON datasets]
        CACHE[In-memory TTL cache]
    end

    subgraph External["External free services"]
        OM[Open-Meteo]
        OSM[Overpass / OSM]
        WC[Wikimedia Commons]
        OFM[OpenFreeMap tiles]
    end

    C --> R1
    A --> R1
    A --> R2
    P --> R3
    R1 --> DB
    R2 --> S1
    R2 --> S2
    S1 --> J
    S2 --> J
    R3 --> S3
    R3 --> CACHE
    S2 --> CACHE
    S3 --> WC
    R3 --> OM
    R4 --> OM
    R4 --> OSM
    M --> OFM
```

## 6.2 Component responsibilities

| Component | Responsibility |
| --- | --- |
| `frontend/src/pages` | Route-level screens for landing, city, citizen and authority |
| `frontend/src/components` | Layout, map, charts, domain badges, UI primitives |
| `frontend/src/lib` | API client, hooks, risk scorer, formatting utilities |
| `frontend/src/data` | Bundled grid, localities, incidents and weather demo data |
| `backend/app/routers` | HTTP endpoints and request validation |
| `backend/app/services` | Business logic: risk, hydrology, susceptibility, weather, photos, works |
| `backend/app/ingestion` | Manual CLI ingestion from Open-Meteo and Overpass |
| `backend/app/models` | SQLAlchemy tables |
| `backend/app/schemas` | Pydantic request/response models and enums |
| `backend/app/geospatial` | Dataset loading and grid helpers |
| `scripts/` | Node scripts that build the grid and export frontend/backend data |

## 6.3 Request flows

### Citizen submits a complaint

```text
Citizen form
  → POST /api/v1/complaints
    → validate category, coordinates, required fields
    → map coordinates to grid cell and locality
    → read current risk for that cell
    → insert complaints row + initial complaint_events row
    → return complaint with reference number and timeline
  → frontend shows confirmation and reference
```

### Authority opens the risk map

```text
/authority/risk-map
  → GET /api/v1/risk/surface (live rain by default)
    → fetch live weather (5-minute cache)
    → compute TWI from cached D8 terrain
    → load OSM built-up shares (fallback to proxy)
    → score all 1,887 cells
    → return summary + top cells + compact cells
  → MapLibre colours each 250 m polygon
```

### City page loads

```text
/city
  → GET /api/v1/live/weather
  → GET /api/v1/risk/surface
  → GET /api/v1/city/works
  → GET /api/v1/media/nearby?lat&lng
  → render weather, rain bars, risk ring, hotspots, works, photos
```

## 6.4 Data flow

```mermaid
flowchart LR
    subgraph Build["Grid build — offline scripts"]
        OSM[OSM boundary] --> GRID[250 m grid]
        DEM[Copernicus DEM] --> GRID
        ROADS[OSM roads and waterways] --> GRID
        GRID --> FE[Frontend JSON]
        GRID --> BE[Backend JSON]
    end

    subgraph Ingest["Manual ingestion — CLI"]
        ARCH[Open-Meteo archive] --> CLI[Ingestion CLI]
        LAND[OSM land use] --> CLI
        WORKS[OSM construction] --> CLI
        CLI --> DB[(SQLite)]
    end

    subgraph Serve["Live serving"]
        OM[Open-Meteo live] --> LIVE[Live weather]
        LIVE --> SURF[Screening surface]
        DB --> SURF
        BE --> SURF
        SURF --> CITY["/city and landing"]
        SURF --> AUTH[Authority screens]
    end
```

## 6.5 Key design decisions

| Decision | Rationale | Trade-off |
| --- | --- | --- |
| 250 m grid | Fine enough for neighbourhood patterns, small enough to render | Not street-level |
| Bundled JSON + API | UI works offline; API adds persistence and live data | Some duplication |
| Two scorers | Prototype screens stay stable; live layer uses better physics | Users must read labels |
| Physical screening, no ML | No verified labels; avoid fake metrics | No accuracy claim |
| Keyless services | Zero cost, reproducible by examiners | Rate limits and outages |
| SQLite default | Zero setup for a college demo | Not production-scale |
| Fixed IST offset | Windows venv lacks tzdata | No DST (India has none) |
| Camel-case JSON | Matches frontend types | Python uses snake_case internally |

---

# 7. Data Sources and Provenance

## 7.1 Source inventory

| Data | Source | Licence / terms | Use |
| --- | --- | --- | --- |
| City boundary | OpenStreetMap relation 16636427 | ODbL 1.0 | Grid clipping |
| Major roads | OpenStreetMap | ODbL 1.0 | Road-density feature |
| Waterways | OpenStreetMap | ODbL 1.0 | Drainage-proximity feature |
| Land-use polygons | OpenStreetMap | ODbL 1.0 | Built-up / green / water shares |
| Construction features | OpenStreetMap via Overpass | ODbL 1.0 | City works layer |
| Elevation | Copernicus DEM GLO-90 via Open-Meteo | CC-BY 4.0 | Elevation and slope |
| Historical weather | Open-Meteo ERA5 archive | CC-BY 4.0 | 30-day rainfall record |
| Forecast weather | Open-Meteo forecast API | CC-BY 4.0 | 7-day outlook |
| Live weather | Open-Meteo `current` + `minutely_15` + `hourly` | CC-BY 4.0 | City pulse and risk input |
| Photographs | Wikimedia Commons | Per-image (CC BY, CC BY-SA, public domain) | City page mosaic |
| Project dates | PIB, Wikipedia, Free Press Journal | Cited per row | Works cards |
| Basemap | OpenFreeMap | © OpenStreetMap contributors | Map tiles |
| Incidents | Generated for this project | Synthetic | Demo history |
| Complaints | Seeded for this project | Synthetic | Demo workflow |
| Population | Illustrative | Simulated | Context only |

## 7.2 What is real, derived, simulated and modelled

This distinction is enforced in the UI and documented in the README.

| Layer | Classification | Explanation |
| --- | --- | --- |
| Boundary, roads, waterways | Verified public data | Directly from OSM |
| Elevation, slope | Verified public data | Copernicus DEM samples |
| Built-up share | Verified public data where mapped | OSM land-use sampling; proxy elsewhere |
| TWI | Derived | Computed from the real DEM |
| Live weather | Verified public data | Open-Meteo current conditions |
| Rainfall forecast | Verified public data | Open-Meteo forecast |
| City project dates | Verified public data | Only where a cited source states a date |
| Photographs | Verified public data | Real Commons images, attributed |
| Risk scores | Model output | Physical screening index, not validated |
| Incidents | Simulated | 316 synthetic reports |
| Population | Simulated | Illustrative |
| Asset register | Simulated | No IMC inventory connected |
| Complaints | Simulated / user-entered | Demo data and local reports |

## 7.3 Licensing and attribution

The application displays:

- "© OpenStreetMap contributors" for map data;
- Open-Meteo attribution for weather;
- per-photo author and licence on every Commons image;
- source name and link for every city project; and
- a README attribution section listing all sources.

No dataset is redistributed in a way that violates its licence. Derived grid data is
generated locally and committed as JSON for reproducibility.

## 7.4 Data quality notes

- OSM land-use coverage is partial: about **48%** of cells (906 of 1,887) contain at least
  one mapped land-use polygon, and 868 have a positive built-up share.
- OSM construction features may lag reality and are not an official schedule.
- Commons has **no geotagged Indore waterlogging or pothole archive**; nearby results are
  place photographs, not defect records.
- Open-Meteo's archive ends about five days before the current date.
- Overpass is intermittently at capacity and returns HTTP 502.

These limitations are surfaced in the interface rather than hidden.

---

# 8. Data Pipeline and Datasets

## 8.1 Grid generation

The pipeline is implemented in `scripts/`:

```bash
node scripts/extract_boundary.mjs    # OSM relation 16636427 → boundary GeoJSON
node scripts/generate_grid.mjs       # 250 m grid clipped to boundary
node scripts/fetch_elevation.mjs     # elevation samples via Open-Meteo (cached)
node scripts/build_frontend_data.mjs # typed frontend data
node scripts/export_backend_data.mjs # plain JSON for FastAPI
```

For each cell the pipeline stores:

| Field | Description |
| --- | --- |
| `id` | Stable cell identifier (e.g. `I1740`) |
| `lng`, `lat` | Cell centre |
| `localityId` | Nearest / containing locality |
| `elevation` | DEM elevation in metres |
| `slope` | Slope in degrees |
| `waterDistance` | Distance to nearest mapped waterway (m) |
| `roadDensity` | Normalised length of major roads in the cell |
| `impervious` | Simulated built-up proxy (fallback) |
| `histWaterlogging` | Simulated incidents within 750 m over 18 months |
| `histRoadDamage` | Simulated road-damage incidents |
| `dataCompleteness` | Share of features with real data |

## 8.2 Land-use sampling

`backend/app/ingestion/features.py` converts OSM land-use polygons into per-cell shares:

1. Each 250 m cell is sampled at **nine points** in a 3 × 3 pattern, 80 m apart.
2. Each point is tested against the polygons with a point-in-polygon test.
3. Overlap precedence is **water > built-up > green**.
4. The resulting shares are stored as values between 0 and 1.

Cells without a mapped polygon keep the bundled proxy and are labelled
`builtup_source: simulated_proxy` in the API response.

## 8.3 Weather ingestion

`python -m app.ingestion.cli weather` performs two imports:

- **Archive:** 30 days of daily rainfall from Open-Meteo ERA5.
- **Forecast:** 7 days of daily rainfall from the forecast endpoint.

Rows are written to `weather_daily` and `weather_forecast`. The newest successful run per
source is recorded in `ingestion_runs`. A failed run stores the HTTP error instead of being
silently dropped. The forecast endpoint reports `stale: true` when the newest success is
older than `FORECAST_STALE_HOURS` (default 12).

## 8.4 Live weather

`GET /api/v1/live/weather` requests:

- `current`: temperature, humidity, wind, weather code and precipitation;
- `minutely_15`: the next 24 hours at 15-minute resolution;
- `hourly`: 24 hourly points for the rain chart.

The response includes a nowcast summary:

```json
{
  "current": { "temperature": 25.2, "precipitation": 0.0, "weatherCode": 3 },
  "nowcastMm": { "next1h": 0.0, "next3h": 0.0, "next24h": 0.0 },
  "hourly": [ { "time": "...", "precipitation": 0.0 } ]
}
```

Responses are cached for five minutes to stay well inside Open-Meteo's free limits.

## 8.5 Construction ingestion

`python -m app.ingestion.cli works` queries Overpass for OSM `construction` features inside
the Indore boundary. The client:

- sends a real `User-Agent` with a URL (Overpass requires it);
- tries three public mirrors;
- uses a relation-area query because the bounding-box query times out;
- treats an empty response as a failure so a busy server cannot wipe stored data; and
- writes successful features to `construction_sites`.

At the time of writing the last successful run stored **0 sites**, because Overpass was at
capacity. The city page therefore shows "no sites stored yet" instead of stale or invented
data.

## 8.6 Photographs

`GET /api/v1/media/nearby?lat&lng&radius&limit` uses the Commons geosearch generator. Each
photo is scored by title relevance, filtered against off-topic words (paintings, flowers,
logos, etc.) and returned with:

- title, author, licence and licence URL;
- Commons page URL;
- image and thumbnail URLs;
- dimensions.

If fewer than three relevant photos are found, the endpoint returns a curated set of eight
verified Indore street/landmark photos and sets `scope: "city"`, with a note that they are
not photos of the exact location.

## 8.7 Dataset summary

| Dataset | Count | Notes |
| --- | --- | --- |
| Grid cells | 1,887 | 250 m, clipped to Indore |
| Localities | 20 | Grouping layer |
| Simulated incidents | 316 | 177 waterlogging, 70 potholes, 39 drainage, 22 road damage, 8 garbage |
| Seed complaints | 24 | Across all five statuses |
| Land-use polygons ingested | 632 | OSM |
| Cells with any mapped land-use | 906 | ≈48% of cells |
| Cells with mapped built-up share | 868 | ≈46% of cells |
| Curated photos | 8 | Real Indore, attributed |
| Sourced projects | 4 | Metro Yellow Line, airport extension, Indore–Ujjain, Ring Road |
| Construction sites stored | 0 | Overpass unavailable at last run |
| Weather archive days | 30 | ERA5 |
| Forecast days | 7 | Open-Meteo |

The ingestion summary reports approximately **32.7% built-up**, **0.9% green** and **0.1%
water** across sampled cells.

---

# 9. Database Design

## 9.1 Entity–relationship diagram

```mermaid
erDiagram
    COMPLAINTS ||--o{ COMPLAINT_EVENTS : has
    COMPLAINTS {
        string id PK
        string ref UK
        string category
        string title
        text description
        string address
        string locality_id
        float lng
        float lat
        string status
        string priority
        string citizen_name
        string citizen_phone
        string assigned_department
        string linked_cell_id
        float risk_at_report
        string image_url
        string image_provenance
        text resolution_note
        string created_at
        string updated_at
    }
    COMPLAINT_EVENTS {
        int id PK
        string complaint_id FK
        string status
        text label
        string at
        string actor
        text note
    }
    WEATHER_DAILY {
        string date PK
        float precipitation_mm
        float temp_max
        float temp_min
        string source
        string fetched_at
    }
    WEATHER_FORECAST {
        string date PK
        float precipitation_mm
        float temp_max
        float temp_min
        string source
        string fetched_at
    }
    CELL_FEATURES {
        string cell_id PK
        float built_up_share
        float green_share
        float water_share
        int samples
        string source
        string fetched_at
    }
    INGESTION_RUNS {
        int id PK
        string source
        string status
        string started_at
        string finished_at
        int rows
        text message
    }
    CONSTRUCTION_SITES {
        string osm_id PK
        string kind
        string name
        float lat
        float lng
        string tags
        string fetched_at
    }
```

## 9.2 Table definitions

### `complaints`

Stores one row per citizen report. `ref` is a human-readable reference number. Coordinates
are stored as floats. `linked_cell_id` joins the report to the 250 m grid. `risk_at_report`
captures the risk score at the time of filing, so later analysis can compare the report with
the model state. `image_url` and `image_provenance` record an optional photo and its origin.

### `complaint_events`

Stores the timeline. Each row has a status, human-readable label, timestamp, actor
(`citizen`, `authority` or `system`) and optional note. The relationship is ordered by `at`
and cascades on delete.

### `weather_daily` and `weather_forecast`

Store daily rainfall and temperature with source and fetch time. They are separate tables
because observations and forecasts have different reliability and retention needs.

### `cell_features`

Stores measured land-use shares per cell. `samples` records how many sample points
contributed. `source` distinguishes OSM ingestion from fallback.

### `ingestion_runs`

An audit trail: source, status, start/finish time, row count and error message. This powers
the authority Data Health page.

### `construction_sites`

Stores OSM construction features with kind, name, coordinates, raw tags and fetch time.

## 9.3 Design notes

- Timestamps are ISO-8601 UTC strings stored as text, so SQLite and PostgreSQL return the
  same wire format.
- Enumerated values are validated by Pydantic and stored as strings for readability.
- Foreign keys cascade on complaint deletion.
- The schema is created automatically at startup for the demo; migrations are future work.
- `DATABASE_URL` can switch to PostgreSQL without code changes.

---

# 10. Predictive Models

## 10.1 Why two models

The project contains two clearly separated scoring components.

| Component | Used by | Purpose | Trained? |
| --- | --- | --- | --- |
| Prototype logistic scorer | Older citizen/authority screens | Stable demo UI | No |
| `hydro-screening-0.2` | `/city`, landing snapshot, `/risk/surface` | Physically based live screening | No |

Keeping them separate avoids breaking the existing interface while allowing the live layer
to use better physics. The UI labels which model produced a number.

## 10.2 Prototype logistic scorer

Implemented in `frontend/src/lib/risk.ts` and ported to `backend/app/services/risk.py`.

### Inputs

- 1 h, 3 h and 24 h rainfall;
- elevation and slope;
- distance to the nearest mapped waterway;
- impervious-surface proxy;
- road density;
- historical incident count;
- locality baseline weight;
- optional drainage multiplier and impervious override.

### Formula

```text
z = -5.35
    + 1.2  · R24
    + 0.5  · R3
    + 0.3  · R1
    + 2.6  · (1 − E)
    + 0.3  · F
    + 0.55 · (1 − D)
    + 0.7  · I
    + 0.3  · Rd
    + 1.0  · H
    + 1.0  · (S_l − 0.5)

P = 1 / (1 + e^(−z))
```

where:

| Symbol | Meaning | Normalisation |
| --- | --- | --- |
| `R1`, `R3`, `R24` | Rainfall intensity / accumulation | Divided by 25, 45 and 120 mm, capped at 1.6 |
| `E` | Normalised elevation | 0 = lowest, 1 = highest |
| `F` | Slope factor | Normalised |
| `D` | Drainage score | `(1 − waterDistance / 1500) × multiplier` |
| `I` | Impervious proxy | 0–1 |
| `Rd` | Road density | 0–1 |
| `H` | Historical incident term | Count divided by 10, capped |
| `S_l` | Locality baseline | 0–1 |

### Classification

| Probability | Level |
| --- | --- |
| `< 0.25` | Low |
| `0.25 – 0.50` | Moderate |
| `0.50 – 0.70` | High |
| `≥ 0.70` | Critical |

### Status

This scorer is **illustrative**. It is not trained, not calibrated and not validated. It
exists so the interface can be built and tested, and its output shape allows a real model to
replace it later without changing page components.

## 10.3 `hydro-screening-0.2`

Implemented in `backend/app/services/susceptibility.py` and `hydrology.py`.

### Step 1 — D8 flow direction and accumulation

For each cell, the algorithm inspects the eight neighbours and selects the steepest
downslope direction:

```text
gradient = (elevation(cell) − elevation(neighbour)) / distance
distance = 250 m (orthogonal) or 250√2 m (diagonal)
```

Cells with no lower neighbour are sinks and retain their upstream area. Accumulation is
computed by processing cells from highest to lowest elevation.

### Step 2 — Topographic Wetness Index

```text
a   = upslopeCells × 250 m
β   = max(slope, 0.2°)
TWI = ln(a / tan β)
```

TWI is then min–max normalised across the grid to `W ∈ [0, 1]`, where higher means wetter,
flatter and downstream.

### Step 3 — Rainfall factor

```text
Rf = 0.45 · min(1.6, r1 / 25)
   + 0.25 · min(1.6, r3 / 45)
   + 0.45 · min(1.6, r24 / 120)
```

### Step 4 — Screening score

```text
G = 1 − min(1, waterDistance / 1500)

z = −4.9
    + 2.6 · W
    + 1.3 · B
    + 0.9 · G
    + 0.5 · Rd
    + 2.0 · Rf

P = 1 / (1 + e^(−z))
```

where:

| Symbol | Meaning | Source |
| --- | --- | --- |
| `W` | Normalised TWI | Derived from real DEM |
| `B` | Built-up share | OSM land use where mapped, otherwise proxy |
| `G` | Drainage gap | Real OSM waterway distance |
| `Rd` | Road density | Real OSM roads |
| `Rf` | Rainfall factor | Live Open-Meteo nowcast |

### Step 5 — Classification

The same thresholds as the prototype scorer are used: low `< 0.25`, moderate `0.25–0.50`,
high `0.50–0.70`, critical `≥ 0.70`.

### Model card

```json
{
  "id": "hydro-screening-0.2",
  "name": "Terrain-wetness screening index",
  "kind": "physically-based screening index",
  "trained": false,
  "validated": false,
  "note": "Combines DEM-derived topographic wetness, real OSM land-use and waterway proximity with a live rainfall nowcast. Weights follow standard wetness and flash-flood screening practice. There are no verified Indore waterlogging labels, so this model has not been trained, calibrated or validated."
}
```

### Worked example (dry day)

On 25 November 2026, with 0.0 mm of rain in the nowcast:

| Metric | Value |
| --- | --- |
| Mean probability | 10.32% |
| Highest cell | `I0494` |
| Highest probability | 44.85% |
| Cells with mapped land-use | 906 |
| Rainfall inputs | 0 / 0 / 0 mm |
| Cells scored | 1,887 |

The non-zero baseline comes from terrain and land-use terms. It is a **relative screening
score**, not a calibrated flood probability. A dry day still ranks low-lying, heavily
built-up cells above higher, greener ones.

## 10.4 Simulator

`POST /api/v1/risk/simulate` re-scores the prototype formula under changed rainfall,
drainage and imperviousness. It answers questions such as:

- What happens if 60 mm falls in three hours?
- How much does improving drainage reduce the score?
- Which cells move from moderate to high?

It is a **sensitivity tool**, not a forecast. The live screening model can be explored by
changing the rainfall inputs in the request to `/risk/surface`.

## 10.5 Why there is no trained ML model

A supervised model requires labels: verified records of where and when waterlogging
occurred. For Indore, no open, consistent, georeferenced label set is available to this
project. The 316 incidents in the repository are synthetic. Training on them would:

1. learn the generator's assumptions rather than reality;
2. produce high metrics that measure self-consistency, not predictive skill; and
3. mislead anyone reading the report.

The project therefore stops at a transparent physical screening index and states the gap
explicitly. This is a deliberate methodological choice, not an omission.

## 10.6 How the models should be interpreted

- Scores are **relative within Indore**, not absolute flood probabilities.
- A score of 40% does not mean "40% chance of flooding"; it means the cell ranks high on
  the combined terrain, land-use, drainage and rainfall terms.
- Scores must not be used for engineering design, insurance or emergency response.
- When verified labels become available, the same feature set can support calibration and
  supervised learning.

---

# 11. API Design

## 11.1 Conventions

- Base path: `/api/v1`.
- Query and path parameters use `snake_case`.
- JSON responses use `camelCase` to match the TypeScript client.
- Errors use standard HTTP status codes with a JSON `detail` field.
- Interactive documentation is available at `/docs`.
- CORS origins are configured through environment variables.

## 11.2 Endpoint catalogue

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Liveness |
| GET | `/health/ready` | Database readiness |
| GET | `/api/v1/meta` | Model card, grid info, provenance, disclaimers |
| GET | `/api/v1/localities` | 20 Indore localities |
| GET | `/api/v1/grid` | 1,887 grid cells and metadata |
| GET | `/api/v1/incidents` | Simulated incidents, filterable |
| GET | `/api/v1/complaints` | List with status/priority/category/search filters |
| POST | `/api/v1/complaints` | Create a complaint and link its cell |
| GET | `/api/v1/complaints/{id}` | Complaint with timeline |
| PATCH | `/api/v1/complaints/{id}` | Update status/priority, append event |
| POST | `/api/v1/complaints/{id}/notes` | Add a timeline note |
| GET | `/api/v1/risk` | Full risk surface for a category and inputs |
| GET | `/api/v1/risk/summary` | Compact summary and top cells |
| GET | `/api/v1/risk/surface` | `hydro-screening-0.2`, live rain by default |
| GET | `/api/v1/risk/cells/{cell_id}` | Single cell with factors |
| POST | `/api/v1/risk/simulate` | Re-score under a scenario |
| GET | `/api/v1/weather/daily` | Stored daily weather |
| GET | `/api/v1/weather/forecast` | Stored forecast with staleness flag |
| GET | `/api/v1/ingestion/runs` | Ingestion audit trail |
| GET | `/api/v1/ingestion/features/summary` | Land-use coverage summary |
| GET | `/api/v1/ingestion/features/{cell_id}` | Land-use shares for a cell |
| GET | `/api/v1/live/weather` | Live current conditions and nowcast |
| GET | `/api/v1/media/nearby` | Licensed Commons photos near a point |
| GET | `/api/v1/city/works` | Sourced projects and mapped construction |

## 11.3 Example — risk surface

```http
GET /api/v1/risk/surface?rain1h=0&rain3h=0&rain24h=0
```

If the three rainfall parameters are omitted, the endpoint uses the live Open-Meteo
nowcast and sets `source` to `open-meteo-live`. If Open-Meteo is unreachable it falls back
to the demo scenario and sets `source` to `demo-fallback`. Explicit parameters set
`source` to `request`.

```json
{
  "model": {
    "id": "hydro-screening-0.2",
    "trained": false,
    "validated": false
  },
  "inputs": { "rain1h": 0, "rain3h": 0, "rain24h": 0, "source": "request" },
  "summary": {
    "meanProbability": 0.1032,
    "counts": { "low": 1839, "moderate": 48, "high": 0, "critical": 0 },
    "totalCells": 1887,
    "cellsWithMeasuredBuiltUp": 906
  },
  "topCells": [
    {
      "cellId": "I0494",
      "probability": 0.4485,
      "level": "moderate",
      "wetness": 0.899,
      "builtUpShare": 0.736,
      "builtUpSource": "simulated_proxy"
    }
  ],
  "cells": ["… 1,887 compact rows …"]
}
```

> The values above are the dry-day output after the mapped-land-use fallback fix. Live
> values change with rainfall; read the live response for current numbers.

## 11.4 Example — create a complaint

```http
POST /api/v1/complaints
Content-Type: application/json

{
  "category": "waterlogging",
  "title": "Knee-deep water near the bus stop",
  "description": "Water has been standing since last night and is entering shops.",
  "address": "AB Road, near Palasia bus stop",
  "locality_id": "palasia",
  "lng": 75.8866,
  "lat": 22.7244,
  "citizen_name": "Demo Citizen",
  "citizen_phone": "9000000000",
  "priority": "high"
}
```

The service:

1. validates the category and coordinates;
2. finds the containing grid cell and locality;
3. reads the current risk for that cell;
4. creates the complaint with a reference number and `submitted` status;
5. appends the first timeline event; and
6. returns the full complaint.

## 11.5 Error handling

| Situation | Response |
| --- | --- |
| Unknown complaint | `404` with `detail` |
| Invalid category or coordinates | `422` validation error |
| External weather timeout | Cached value or `503` with a clear message |
| Overpass failure | Ingestion run marked failed; stored data preserved |
| Commons failure | Curated fallback where possible; otherwise empty list with note |

---

# 12. Frontend Design and Implementation

## 12.1 Stack and design system

The frontend is a Vite + React + TypeScript single-page application. Tailwind provides
utility styling; a small shadcn-style component layer provides buttons, cards, badges,
dialogs, tooltips and toasts. Lucide supplies icons. Inter is bundled locally so the app
does not depend on Google Fonts.

The visual language is deliberately calm: dark authority surfaces, light citizen surfaces,
teal accents, and colour-blind-safe risk colours from green through amber and orange to red.

## 12.2 Routes

| Route | Page | Purpose |
| --- | --- | --- |
| `/` | Landing | Role selection, live snapshot, portal cards |
| `/city` | City Pulse | Live weather, rain, risk, works and photos |
| `/guide` | Guide | Plain-language help and data labels |
| `/citizen` | Citizen Dashboard | Personal overview and local risk |
| `/citizen/report` | Report Issue | Complaint form with map and photo |
| `/citizen/complaints` | My Complaints | List and filters |
| `/citizen/complaints/:id` | Complaint Detail | Timeline and status |
| `/citizen/risk` | Locality Risk | Local risk and factors |
| `/authority` | Authority Dashboard | City risk overview |
| `/authority/risk-map` | Future Risk Map | Grid risk surface |
| `/authority/predictions` | Prediction Explorer | Per-cell explanation |
| `/authority/infrastructure` | Infrastructure | Drainage and road assets |
| `/authority/data` | Data Health | Ingestion audit |
| `/authority/simulator` | Simulator | Rainfall what-if |
| `/authority/actions` | Preventive Actions | Prioritised queue |
| `/authority/complaints` | Complaint Management | Filters and updates |
| `/authority/complaints/:id` | Complaint Detail | Authority action panel |
| `*` | Not Found | Friendly fallback |

## 12.3 Page descriptions

### Landing page (`/`)

A short, graphics-first introduction: the project name, a one-line promise, a live rain
badge, a compact stat strip and two portal cards. It also links to `/city`. The risk
snapshot uses the **live surface model** and the grid map, so its numbers agree with
`/city`. If the API is offline it falls back to the bundled scorer and says so.

### City Pulse (`/city`)

The most visual page. It shows:

- current temperature, condition, humidity, wind and rain from Open-Meteo;
- a 24-hour rainfall bar chart with an explicit "no rain expected" state;
- a mean-risk ring with critical and high counts;
- the top five hotspot cells;
- sourced city project cards with citations and "as of" dates;
- mapped OSM construction sites when available; and
- a six-photo mosaic of real Indore streets and landmarks with author and licence.

Loading placeholders are used instead of misleading empty states.

### Guide page (`/guide`)

Explains how to choose a portal, what a risk percentage means, how to read the map, what
each data label means, key terms and common questions. It is the main defence against
misinterpretation.

### Citizen pages

- **Dashboard:** greeting, local risk, recent complaints and quick actions.
- **Report:** category picker, title, description, address, map pin, optional photo,
  priority and consent note. The form validates required fields and shows the linked cell.
- **My Complaints:** searchable list with status and priority filters.
- **Complaint Detail:** reference, status stepper, full timeline, location and linked risk.
- **Locality Risk:** locality selector, risk distribution and plain-language factors.

### Authority pages

- **Overview:** headline risk summary from the API, with `Live API`, `Syncing…` and
  `Bundled fallback` states.
- **Future Risk Map:** full-screen grid map with legend, cell selection and risk details.
- **Prediction Explorer:** choose a cell and see each factor's contribution.
- **Infrastructure:** drainage and road asset context, with simulated-data labels.
- **Data Health:** last ingestion runs, row counts, errors and forecast staleness.
- **Simulator:** sliders for rainfall, drainage and imperviousness, with immediate re-score.
- **Preventive Actions:** prioritised queue with rationale and status.
- **Complaint Management:** table, filters, search and status updates.

## 12.4 Live data hooks

| Hook | Endpoint | Behaviour |
| --- | --- | --- |
| `useLiveWeather` | `/live/weather` | 15 s timeout, offline state |
| `useRiskSurface` | `/risk/surface` | 15 s timeout, live/offline state |
| `useCityPulse` | weather + surface + works + photos | Parallel fetch with per-section errors |

Each hook uses `AbortController`, cleans up on unmount and exposes a `reload` function.

## 12.5 Map rendering

`IndoreMap` wraps MapLibre and supports:

- OSM boundary outline;
- 250 m grid fill coloured by risk or by change;
- optional heatmap;
- incident points;
- locality labels and dots;
- selected-cell highlighting;
- light and dark themes;
- a plain-background fallback if tiles fail.

The grid is drawn as GeoJSON polygons generated from cell centres, so it remains visible
even when the basemap cannot load.

## 12.6 Responsiveness and accessibility

- Layouts collapse to a single column on mobile.
- Navigation becomes a sheet/drawer.
- Maps expose `aria-label` and keyboard controls.
- Colour is never the only signal; badges and text labels accompany risk colours.
- Focus states are visible, and interactive elements are real buttons or links.

---

# 13. Complaint Management Lifecycle

## 13.1 States

```text
submitted → under_review → inspection_scheduled → in_progress → resolved
```

| State | Meaning |
| --- | --- |
| `submitted` | Complaint received, validated and geo-tagged |
| `under_review` | Zone office reviewing the report and risk context |
| `inspection_scheduled` | Field inspection scheduled with the department |
| `in_progress` | Crew assigned and work order opened |
| `resolved` | Work completed and marked resolved |

## 13.2 Creation flow

1. The citizen chooses a category.
2. The form captures title, description, address, map location, priority and optional photo.
3. The backend validates the payload and maps the point to a grid cell.
4. The current risk for that cell is stored as `risk_at_report`.
5. The department is assigned from the category.
6. The complaint is inserted with a reference number and `submitted` status.
7. The first timeline event is written.
8. The response returns the complaint, reference and timeline.

## 13.3 Department routing

| Category | Department |
| --- | --- |
| Potholes | Roads & Bridges Department |
| Road damage | Roads & Bridges Department |
| Waterlogging | Stormwater & Drainage Cell |
| Drainage | Stormwater & Drainage Cell |
| Garbage | Solid Waste Management |
| Other | Indore Municipal Corporation — Zone Office |

## 13.4 Authority flow

An authority user can:

- filter by status, priority, category and free text;
- open a complaint and read the citizen description and timeline;
- change status and priority;
- add a note; and
- mark a complaint resolved with a resolution note.

Every change appends a `complaint_events` row with actor `authority` and a timestamp.

## 13.5 Seed data

The demo ships 24 seed complaints across all five statuses: 4 submitted, 6 under review,
3 inspection scheduled, 4 in progress and 7 resolved. They provide a realistic list for
demonstration without pretending to be real citizen records.

---

# 14. Implementation and Deployment

## 14.1 Repository structure

```text
civiclens-x/
├── frontend/
│   ├── src/
│   │   ├── components/     # layout, map, charts, domain, ui
│   │   ├── data/           # bundled grid, localities, incidents, weather
│   │   ├── lib/            # api client, hooks, risk scorer, utils
│   │   ├── pages/          # landing, city, guide, citizen, authority
│   │   ├── store/          # local demo store
│   │   └── types/          # shared TypeScript types
│   ├── package.json
│   └── vite.config.ts
├── backend/
│   ├── app/
│   │   ├── core/           # configuration
│   │   ├── data/           # JSON datasets
│   │   ├── database/       # engine and session
│   │   ├── geospatial/     # dataset helpers
│   │   ├── ingestion/      # Open-Meteo, Overpass, features, CLI
│   │   ├── models/         # SQLAlchemy tables
│   │   ├── routers/        # API endpoints
│   │   ├── schemas/        # Pydantic models and enums
│   │   ├── services/       # risk, hydrology, susceptibility, weather, photos, works
│   │   └── main.py
│   ├── tests/
│   └── requirements.txt
├── scripts/                # grid and data build scripts
├── docs/
├── docker-compose.yml
└── README.md
```

## 14.2 Local setup

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

API: <http://127.0.0.1:8000> · Docs: <http://127.0.0.1:8000/docs>

### Frontend

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

App: <http://localhost:5173>

### Environment variables

| Variable | Purpose | Default |
| --- | --- | --- |
| `DATABASE_URL` | SQLAlchemy connection string | `sqlite:///./civiclens.db` |
| `CORS_ORIGINS` | Allowed frontend origins | Local dev origins |
| `USER_AGENT` | Required by Overpass and Commons | Project name + repo URL |
| `FORECAST_STALE_HOURS` | Forecast freshness threshold | `12` |
| `VITE_API_BASE_URL` | Frontend API base | `http://127.0.0.1:8000` |
| `GEMINI_API_KEY` | Optional future explanations | Empty |

No key is required for any current feature.

## 14.3 Ingestion commands

```powershell
cd backend
.\.venv\Scripts\activate
python -m app.ingestion.cli weather    # archive + forecast
python -m app.ingestion.cli landuse    # OSM landuse → cell shares
python -m app.ingestion.cli works      # OSM construction sites
python -m app.ingestion.cli all
```

Ingestion is manual by design. The API does not call external services at startup, so the
demo starts quickly and predictably.

## 14.4 Docker

```bash
docker compose up --build
```

- Frontend: <http://localhost:8080>
- API docs: <http://localhost:8000/docs>

The stack runs the frontend behind nginx and the API on SQLite in a named volume. Set
`DATABASE_URL` to a PostgreSQL/PostGIS instance if needed.

## 14.5 Notable implementation details

| Detail | Reason |
| --- | --- |
| Fixed IST offset (`UTC+05:30`) | The Windows virtual environment lacks `tzdata`, so `ZoneInfo("Asia/Kolkata")` fails |
| User-Agent includes a URL | Wikimedia Commons returns 403 without it |
| Overpass relation-area query | Bounding-box queries time out for Indore |
| Empty Overpass response treated as failure | Prevents a busy server from wiping stored data |
| In-memory TTL cache | Keeps live endpoints fast and inside free limits |
| 5-minute weather cache | Balances freshness and rate limits |
| Grid polygons from cell centres | Map stays usable without basemap tiles |
| Camel-case JSON | Matches TypeScript interfaces directly |
| `baseUrl` avoided in `tsconfig` | TypeScript 7 removed it |

---

# 15. Testing and Validation

## 15.1 Strategy

Testing is layered:

1. **Unit and integration tests** for the backend using pytest and FastAPI's test client.
2. **Static checks** with Ruff for Python and Oxlint for TypeScript.
3. **Production build** with `tsc -b && vite build`.
4. **Manual browser verification** with headless Chrome against the running app.
5. **Live endpoint checks** against real Open-Meteo, Commons and the local database.

## 15.2 Backend test suite

The suite contains **36 tests** across six files:

| File | Tests | Coverage |
| --- | --- | --- |
| `test_complaints.py` | 12 | Create, list, filter, detail, update, notes, validation |
| `test_health.py` | 3 | Liveness and readiness |
| `test_ingestion.py` | 4 | Ingestion runs, feature summary, stored weather |
| `test_live.py` | 6 | Hydrology, screening model, live weather, photo filtering, city works |
| `test_meta.py` | 4 | Metadata, localities, grid, incidents |
| `test_risk.py` | 7 | Risk surface, summary, cell detail, simulation |

Result:

```text
....................................                                     [100%]
36 passed
```

`ruff check app tests` reports **All checks passed**.

## 15.3 Frontend verification

- `npm run build` completes successfully.
- Oxlint reports only pre-existing fast-refresh and component-export warnings, no errors.
- Headless Chrome verification confirmed:
  - the landing page renders the live rain badge, stats and grid map;
  - `/city` loads 6 photos, all with non-zero natural width;
  - no section remains stuck on "Loading";
  - the risk surface, works and photo sections all render.

## 15.4 Live verification results

| Check | Result |
| --- | --- |
| Live weather | 25.2 °C, 0.0 mm at test time |
| Risk surface | 1,887 cells, mean 10.32%, top `I0494` at 44.85% |
| Photos | 6 returned with author and licence |
| City works | 4 sourced projects, 0 mapped construction sites |
| Data health | Last ingestion run visible |
| Offline fallback | Landing and authority overview fall back cleanly |

## 15.5 What testing does not prove

- It does not prove predictive accuracy; no labelled data exists.
- It does not prove production scalability; SQLite and a single process are demo choices.
- It does not prove accessibility conformance; manual checks are not a formal audit.
- It does not prove the correctness of OSM or Open-Meteo data.

These are stated openly rather than implied away.

---

# 16. Results and Discussion

## 16.1 Functional results

The prototype delivers:

- a working role-selection landing page;
- a complete citizen flow from report to timeline;
- a complete authority flow from risk map to complaint update;
- a live city page with real weather, works and photos;
- persistent complaints with department routing;
- a data-health page for ingestion; and
- consistent provenance labels.

## 16.2 Live data results

At the time of verification:

- Open-Meteo returned current conditions and a 24-hour nowcast;
- the screening model scored all 1,887 cells in well under a second after cache warm-up;
- Commons returned licensed Indore photographs with attribution;
- the works endpoint returned four sourced projects;
- Overpass returned no construction features, and the UI correctly showed none.

The last point is important: a less honest project would have filled the gap with invented
sites. Civic Lens shows the empty state.

## 16.3 Model output results

On a dry day the mean screening score was **10.32%**, with the highest cell at **44.85%**.
Because the rainfall term was zero, this ranking came entirely from terrain wetness, built-up
share, drainage proximity and road density. That is the expected behaviour of a physical
screening index: even without rain, low and heavily built cells rank higher. The mean rose
from an earlier 7.76% after cells with no mapped land-use were correctly switched from a
measured zero to the bundled proxy; the earlier value understated their built-up share.

The result should be read as a **relative ranking**, not as a calibrated probability. The
report repeats this because it is the most likely source of misinterpretation.

## 16.4 Discussion

The project demonstrates that useful urban screening does not require a trained model or
paid data. It requires:

1. a clean spatial unit (the 250 m grid);
2. real terrain and land-use inputs;
3. a live rainfall signal;
4. a transparent formula; and
5. honest labels.

The hardest part was not the UI or the API; it was **data provenance**. Open datasets are
partial, inconsistent and sometimes unavailable. The engineering response was to make
failure visible: fallbacks, stale flags, source labels and empty states.

The second hardest part was **resisting fake accuracy**. A student project is rewarded for
impressive metrics, but inventing them would undermine the entire premise. The decision to
ship an unvalidated physical index, clearly labelled, is the project's main methodological
contribution.

## 16.5 Figures to include

Insert your own screenshots at these points:

| Figure | Suggested content |
| --- | --- |
| Fig. 1 | Landing page with role cards and live snapshot |
| Fig. 2 | `/city` weather and rain chart |
| Fig. 3 | `/city` risk ring and hotspot list |
| Fig. 4 | `/city` works cards and photo mosaic |
| Fig. 5 | Citizen report form with map pin |
| Fig. 6 | Complaint detail timeline |
| Fig. 7 | Authority overview |
| Fig. 8 | Future risk map with legend |
| Fig. 9 | Prediction explorer factor breakdown |
| Fig. 10 | Simulator before/after |
| Fig. 11 | Complaint management table |
| Fig. 12 | Data health page |
| Fig. 13 | API docs (`/docs`) |
| Fig. 14 | Test run output |

---

# 17. Limitations

1. **No verified labels.** There is no trained model and no accuracy metric. The screening
   index is physically based and unvalidated.
2. **Two scoring paths.** Older screens use the prototype scorer; `/city` and the landing
   snapshot use the live index. They can disagree, and the UI labels which is which.
3. **Partial land-use coverage.** About 46% of cells have a mapped OSM land-use polygon;
   the rest use a proxy.
4. **Overpass instability.** Construction ingestion can fail for hours. The city page then
   shows no mapped sites rather than stale data.
5. **No local defect photos.** Commons has no geotagged Indore waterlogging or pothole
   archive. Photos are city context, not defect evidence.
6. **Missing completion dates.** Several major works have no published completion date; the
   UI leaves the field blank instead of guessing.
7. **Synthetic incidents and complaints.** The 316 incidents and 24 seed complaints are
   demo data.
8. **No authentication.** Portals are role-selection demos, not secure systems.
9. **Local-only complaint state in older screens.** The API-backed flow persists, but some
   legacy screens still use browser storage.
10. **SQLite and single process.** Suitable for a demo, not for production load.
11. **Basemap dependency.** Tiles need network access; the grid still renders without them.
12. **Bundle size.** MapLibre and Recharts are loaded eagerly; code splitting is future work.
13. **No formal accessibility audit.** Basic checks only.
14. **Not for operational use.** Scores must not drive real engineering or emergency
    decisions.
15. **Metadata lag.** `GET /meta` still describes the original prototype scorer; the live
    screening model card is returned by `GET /risk/surface`. Unifying the two is a small
    but pending cleanup.

---

# 18. Future Work

| Area | Next step |
| --- | --- |
| Labels | Partner with IMC or a research group to obtain verified waterlogging records |
| Model | Calibrate the screening index; later train and validate a supervised model |
| Validation | Report precision, recall, calibration and spatial cross-validation honestly |
| Data | Add drain network, culvert capacity and waste-collection data |
| Real-time | Add sensor or CCTV ingestion where legally available |
| Photos | Allow citizens to attach verified before/after photos with consent |
| Explanations | Add optional Gemini-generated plain-language summaries with rule-based fallback |
| Integration | Move every screen to the live API and remove bundled duplication |
| Performance | Code-split MapLibre and Recharts; add server-side tile caching |
| Deployment | PostgreSQL/PostGIS, container orchestration and monitoring |
| Accessibility | Formal WCAG audit and keyboard testing |
| Mobile | Progressive web app with offline report drafts |
| Evaluation | User study with citizens and municipal staff |

The most important next step is **verified labels**. Everything else is engineering; labels
are the scientific bottleneck.

---

# 19. Conclusion

Civic Lens shows that a small, well-scoped civic intelligence system can be built from
free and open data without exaggerating what it knows. It joins citizen reports, terrain,
land use, drainage proximity and live rainfall into a single workflow for Indore. It gives
citizens a way to report and follow issues, and authorities a way to see risk, understand
its drivers, test scenarios and manage complaints.

The project's defining choice is honesty. It does not claim a trained model, a measured
accuracy or complete data coverage. Instead it ships a transparent physical screening index,
labels every layer by provenance, and documents its gaps. That makes it a defensible college
project and a sound foundation for the harder work that follows: obtaining verified labels,
calibrating the index and eventually validating a supervised model.

---

# 20. References

1. OpenStreetMap contributors. *OpenStreetMap*. <https://www.openstreetmap.org> (ODbL 1.0).
2. Open-Meteo. *Free Weather API*. <https://open-meteo.com> (CC-BY 4.0).
3. Copernicus. *Copernicus DEM GLO-90*. European Space Agency.
4. Wikimedia Commons. <https://commons.wikimedia.org> (per-image licences).
5. OpenFreeMap. <https://openfreemap.org>.
6. FastAPI. <https://fastapi.tiangolo.com>.
7. SQLAlchemy. <https://www.sqlalchemy.org>.
8. React. <https://react.dev>.
9. MapLibre GL JS. <https://maplibre.org>.
10. Recharts. <https://recharts.org>.
11. Tailwind CSS. <https://tailwindcss.com>.
12. Beven, K. J., and Kirkby, M. J. "A physically based, variable contributing area model of
    basin hydrology." *Hydrological Sciences Bulletin*, 1979.
13. O'Callaghan, J. F., and Mark, D. M. "The extraction of drainage networks from digital
    elevation data." *Computer Vision, Graphics, and Image Processing*, 1984.
14. Press Information Bureau. *Indore Metro* press release.
    <https://www.pib.gov.in>.
15. Wikipedia. *Indore Metro*. <https://en.wikipedia.org/wiki/Indore_Metro>.
16. Free Press Journal. *Indore–Ujjain Metro only after Simhastha 2028*.
    <https://www.freepressjournal.in>.
17. Civic Lens repository. <https://github.com/DKP-RGB/civiclens-x>.

---

# 21. Appendices

## Appendix A — Sample API responses

### `GET /api/v1/meta` (abridged, actual field names)

```json
{
  "app": "Civic Lens",
  "phase": "4 - public data ingestion (frontend still runs on bundled data)",
  "city": "Indore",
  "grid": { "cellSizeMeters": 250, "totalCells": 1887 },
  "model": {
    "name": "Waterlogging risk - prototype scorer",
    "version": "0.1.0-prototype",
    "algorithm": "Transparent logistic scoring (XGBoost planned for Phase 5)",
    "status": "API prototype - no trained ML model yet",
    "horizonHours": 24,
    "trainedAt": null,
    "metrics": { "precision": null, "recall": null, "f1": null, "prAuc": null },
    "dataSources": ["…"],
    "disclaimer": "Prototype only. Risk values are illustrative…"
  },
  "localities": ["… 20 items …"],
  "provenance": ["…"],
  "disclaimers": ["…"]
}
```

> `/meta` still describes the original prototype scorer. The live screening index has its
> own model card, returned by `GET /api/v1/risk/surface` under the `model` key. This is a
> known documentation gap noted in Chapter 17.

### `GET /api/v1/city/works` (abridged)

```json
{
  "asOf": "2026-11-25",
  "projects": [
    {
      "id": "indore-metro-yellow-line",
      "name": "Indore Metro — Yellow Line",
      "status": "operational",
      "summary": "About 17–18 km and 16 stations in service.",
      "sourceName": "Press Information Bureau",
      "sourceUrl": "https://www.pib.gov.in/..."
    }
  ],
  "sites": [],
  "lastIngestedAt": "2026-11-25T12:32:03.846Z"
}
```

## Appendix B — Command reference

```powershell
# Backend
cd backend
.\.venv\Scripts\activate
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
python -m pytest -q
python -m ruff check app tests

# Ingestion
python -m app.ingestion.cli weather
python -m app.ingestion.cli landuse
python -m app.ingestion.cli works

# Frontend
cd frontend
npm install
npm run dev
npm run build
npm run lint
```

## Appendix C — Viva questions and short answers

**Q1. Is this a machine-learning project?**
It contains model output, but no trained ML model. It uses a physically based screening
index because no verified Indore waterlogging labels exist. Training on synthetic incidents
would produce meaningless metrics.

**Q2. What is TWI?**
The topographic wetness index, `ln(a / tan β)`. It measures how wet and flat a location is,
given its upslope contributing area and slope. It is computed here from the real DEM using
D8 flow accumulation.

**Q3. Why 250 m cells?**
They are fine enough to show neighbourhood patterns and coarse enough to render 1,887
polygons smoothly in a browser.

**Q4. How do you know the data is real?**
Every layer is labelled. Boundary, roads, waterways, elevation, land use, weather and photos
come from cited public sources. Incidents, population and assets are simulated and labelled
as such. The README and `/guide` explain the difference.

**Q5. What happens when an external API fails?**
The system falls back: cached weather, bundled scorer, curated photos, empty construction
state. It never invents data.

**Q6. Can this be used by the municipal corporation today?**
No. It is a prototype with simulated complaints, no authentication and an unvalidated model.
It is a foundation, not an operational system.

**Q7. What is the biggest limitation?**
The absence of verified labels. That blocks training, calibration and any honest accuracy
claim.

**Q8. What would you do with more time?**
Obtain verified waterlogging records, calibrate the screening index, validate it with
spatial cross-validation, and connect the remaining screens to the live API.

## Appendix D — Screenshot checklist

- [ ] Landing page, desktop
- [ ] Landing page, mobile
- [ ] City pulse, weather and rain chart
- [ ] City pulse, risk ring and hotspots
- [ ] City pulse, works and photos
- [ ] Guide page
- [ ] Citizen dashboard
- [ ] Report form with map
- [ ] Complaint detail timeline
- [ ] Locality risk
- [ ] Authority overview
- [ ] Future risk map
- [ ] Prediction explorer
- [ ] Infrastructure
- [ ] Simulator
- [ ] Preventive actions
- [ ] Complaint management
- [ ] Data health
- [ ] API docs
- [ ] Test output
- [ ] Database tables (optional)

## Appendix E — Glossary

| Term | Meaning |
| --- | --- |
| DEM | Digital Elevation Model |
| D8 | Eight-direction flow routing algorithm |
| TWI | Topographic Wetness Index |
| OSM | OpenStreetMap |
| ODbL | Open Database Licence |
| GIS | Geographic Information System |
| SPA | Single-Page Application |
| API | Application Programming Interface |
| CORS | Cross-Origin Resource Sharing |
| TTL | Time To Live (cache expiry) |
| IST | Indian Standard Time, UTC+05:30 |
| IMC | Indore Municipal Corporation |
| PIB | Press Information Bureau |

---

**End of report.**
