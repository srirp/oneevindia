# OneEV India --- Project Discovery & Website-First Build Brief

**Document purpose:** Give a local LLM coding agent the product context,
initial requirements, data strategy, architecture direction, and
validation tasks for building a unified EV charging discovery website
for India.

**Project status:** Discovery / pre-development\
**Initial platform:** Responsive website (mobile-first)\
**Initial market:** India\
**Working product name:** OneEV India (temporary; check name and
trademark availability before public launch)

------------------------------------------------------------------------

## 1. Product vision

Build one website where an EV driver in India can discover public
charging stations across multiple charging networks, understand
connector and vehicle compatibility, compare available station
information, and plan where to charge during a journey.

**Vision:** One application. Every EV. Every charging station. Every
journey.

The first release should focus on trustworthy station discovery. It must
not imply that every station has live availability or that all operators
are integrated.

### Why website first?

-   Avoid the initial cost and operational overhead of publishing native
    iOS and Android apps.
-   Deploy an initial website using a suitable free or low-cost hosting
    tier.
-   Validate data quality, user needs, and product usefulness before
    investing in native apps.
-   Make the website responsive so it works well on phones, tablets, and
    desktops.
-   Consider native iOS/Android apps only after the website and data
    integrations prove useful.

Free hosting plans, usage limits, custom-domain charges, database
limits, and commercial terms can change. Verify current provider terms
before choosing a host.

------------------------------------------------------------------------

## 2. The problem

India's public EV charging information is fragmented across
charging-point operators (CPOs), vehicle brands, roaming platforms, map
services, and government datasets.

A driver may need several operator apps to: - Find stations from
different networks. - Check connector compatibility. - View charging
speed and tariffs. - Check whether a connector is available. - Start a
charging session and pay.

The proposed website should bring discovery information together in one
interface.

**Important distinction:** A station directory is not the same as a live
charging network. A listing may have a location and connector details
but no reliable real-time status, tariff, or session-start capability.

------------------------------------------------------------------------

## 3. Existing market and competitors to investigate

The following services were identified during initial research. Their
current feature sets, coverage claims, API availability, and commercial
terms must be independently checked before relying on them.

-   IONAGE
-   ChargeIndia / ChargeIndia Hub
-   PlugOne
-   PlugShare
-   Tata Power EZ Charge
-   Statiq
-   ChargeZone
-   Jio-bp Pulse
-   BPCL eDrive
-   HP e-Charge
-   Zeon Charging
-   Bolt.Earth
-   Kazam
-   ElectricPe
-   Ather Grid
-   MG eHUB

The market already has multi-network discovery and roaming offerings.
Therefore, do not position this product as the first or only EV charging
aggregator without a thorough competitor review.

Potential differentiation: - Clear indication of how fresh each
station's information is. - Vehicle-specific connector compatibility. -
Transparent distinction between verified live status and directory-only
data. - Community reports for broken, inaccessible, or occupied
chargers. - Practical EV route planning and charging-stop suggestions. -
Useful coverage even when an operator does not provide live API access.

------------------------------------------------------------------------

## 4. Data availability: what we know and what remains uncertain

Initial research identified several possible sources. The figures and
claims below are leads, not guaranteed current facts. Validate source
ownership, publication date, schema, completeness, API uptime, and
licensing before implementation.

### 4.1 Government / BEE charging-station data

Potential source: - BEE website:
https://beeindia.gov.in/show_content.php?lang=1&level=2&lid=67&ls_id=345

The Bureau of Energy Efficiency (BEE) has published EV public charging
station information. The initial research suggested that records may
include fields such as: - Station name - Charging point operator - State
/ city - Latitude / longitude - Charger type - Connector type - Charging
capacity - Number of connectors

The dataset is not necessarily real-time. Check the actual downloadable
file, its update date, field definitions, missing values, duplicates,
and terms of use.

### 4.2 Third-party station directory / API

Potential lead: - https://ev-charging-stations-api.vercel.app/

Initial research reported historical figures of approximately: - 29,184
charging stations - 39,640 chargers - 70 operators - 36 states and union
territories - 5,353 cities

Treat these numbers as unverified historical claims. Do not hard-code
them into the product or marketing. Inspect the API, source attribution,
update frequency, rate limits, data licence, and whether the service is
maintained.

### 4.3 Community-maintained dataset

Potential lead: -
https://github.com/reclaimchennai/india-ev-charging-dataset

Initial research described a dataset snapshot dated 1 December 2026,
with approximately: - 30,601 charging stations - 224 operators - 34
states / union territories - 12 source feeds - Power, connector, and
tariff details present for only a subset of records (a prior estimate
was about 47%)

These are reported figures and must be checked against the repository's
current files, commit history, source documentation, and licence. The
repository date and data provenance should be verified. Do not assume a
community dataset is authoritative or suitable for unrestricted
redistribution.

### 4.4 VDYUT API

Potential lead: - https://vdyut.in/map-feed

Initial research indicated public OCPI-related read-only data may be
available for station locations and tariffs, with possible connector and
status fields. Validate: - Actual API endpoints and response schema. -
Whether authentication is required for each endpoint. - Whether live
status is truly provided and how frequently it refreshes. - Coverage and
operator participation. - Terms of service, rate limits, attribution,
and redistribution rights.

Do not assume that all VDYUT information is live or that an
unauthenticated endpoint permits unrestricted commercial reuse.

### 4.5 Government policy and EV Yatra

Potential references: - Ministry of Power consolidated EV charging
infrastructure guidelines (2024 PDF):
https://avantiscdnprodstorage.blob.core.windows.net/legalupdatedocs/31403/Ministry_of_Power_notified_regarding_Charging_Infrastructure_for_Electric_Vehicles_EV_the_revised_consolidated_Guidelines_Standards_APRIL182024.pdf -
PIB / EV Yatra background document:
https://static.pib.gov.in/WriteReadData/specificdocs/documents/2024/mar/doc202431317801.pdf

The policy context indicates efforts to improve public charging-station
information and interoperability. The precise obligations, scope,
responsible entities, current implementation, and availability of a
public API must be checked against the latest official documents and
portal.

**Do not assume a government requirement means every CPO currently
exposes an accessible, documented, unauthenticated API.**

------------------------------------------------------------------------

## 5. Data categories and expected availability

  -----------------------------------------------------------------------
  Data field        Likely source     Expected          Important caveat
                                      availability      
  ----------------- ----------------- ----------------- -----------------
  Station name      BEE / CPO /       Often             Names may differ
                    directory                           across sources

  Operator          BEE / CPO /       Often             Operator aliases
                    directory                           need
                                                        normalisation

  Address           CPO / directory   Often             May be incomplete
                                                        or inconsistent

  Latitude /        BEE / CPO /       Often             Validate
  longitude         directory                           coordinate
                                                        accuracy

  State / city      Dataset /         Often             Standardise names
                    geocoding                           

  Connector type    CPO / dataset     Sometimes         May be missing or
                                                        ambiguous

  Connector count   CPO / dataset     Sometimes         Distinguish
                                                        connector count
                                                        from EVSE count

  Maximum power     CPO / dataset     Sometimes         Per connector,
  (kW)                                                  EVSE, or station
                                                        may differ

  AC / DC type      CPO / dataset     Sometimes         Validate against
                                                        connector
                                                        specification

  Tariff            CPO / OCPI        Sometimes         Can vary by time,
                                                        user, membership,
                                                        or fees

  Opening hours     CPO / venue       Sometimes         Can change
                                                        without API
                                                        updates

  Live availability CPO / OCPI        Limited /         Must have
                                      partner-based     timestamp and
                                                        source

  Live charging     CPO / OCPI        Restricted        May require
  session                                               authorisation

  Start / stop      CPO / roaming     Restricted        Not part of
  session           agreement                           initial website
                                                        scope

  Payment           CPO / roaming     Restricted        Requires
                    agreement                           commercial and
                                                        payment
                                                        integration

  Reviews /         Our users         We create it      Requires
  reliability                                           moderation and
                                                        abuse prevention
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 6. Connector and charging terminology

The product should use a normalised connector dictionary. The following
are examples to support discovery, not a complete or guaranteed list of
every connector deployed in India.

-   CCS2 --- commonly used for DC fast charging in Indian electric cars.
-   CHAdeMO --- DC fast-charging connector used by some vehicle models.
-   Type 2 --- commonly used for AC charging.
-   Bharat AC-001 --- Indian AC charging standard.
-   Bharat DC-001 --- Indian DC charging standard.
-   Light EV AC --- used in some light electric vehicle charging
    contexts.
-   Light EV DC --- used in some light electric vehicle charging
    contexts.

Important implementation rules: 1. Store the source's original connector
label as well as a normalised connector code. 2. Do not infer
compatibility from a vague label. 3. Keep AC and DC separate. 4. Record
power in kW and preserve the source value. 5. Distinguish a charging
station/site, an EVSE/charging unit, and an individual connector. 6. Do
not assume a vehicle supports every connector available at a station. 7.
Vehicle compatibility must be based on exact make, model, model year,
and variant where possible.

------------------------------------------------------------------------

## 7. Vehicle master database

Create a separate vehicle catalogue. It should not be mixed into the
charging-station records.

Suggested fields: - Manufacturer - Model - Model year - Variant / trim -
Vehicle category (car, two-wheeler, three-wheeler, bus, commercial) -
Battery capacity (kWh), with source and whether gross or usable - AC
charging connector - Maximum AC charging power (kW) - DC charging
connector - Maximum DC charging power (kW) - Supported charging
standards - Manufacturer specification URL - Source publication /
verification date - Notes and confidence level

Example manufacturers/models to research: - Mahindra XEV 9e - Tata Nexon
EV - MG Windsor EV - Hyundai Creta Electric - BYD Atto 3

These are examples only. Do not populate specifications from memory or
assume that every model year and variant has identical charging
capability. Verify each record using official manufacturer
manuals/specification sheets or other reliable sources.

The user should be able to select their exact vehicle and see stations
with compatible connectors and adequate charging capability.

------------------------------------------------------------------------

## 8. Data quality and freshness model

This is a core product requirement. Never display unknown information as
if it were live.

Every imported or updated field should retain provenance where
practical: - `source_name` - `source_record_id` - `source_url` -
`fetched_at` - `source_updated_at` (if provided) - `verified_at` -
`confidence` - `licence_or_terms_reference`

For station status, show a clear status category:

-   **Live availability verified** --- received from a trusted operator
    feed with a recent timestamp.
-   **Station listed; availability unknown** --- station exists in a
    directory, but live status is unavailable.
-   **Reported unavailable** --- a recent operator status or
    sufficiently credible report indicates unavailable.
-   **Community-reported issue** --- user report, not
    operator-confirmed.
-   **Information not recently verified** --- source data is old or has
    not been refreshed.

Do not label a station "available" based solely on a static directory
record.

Define configurable freshness thresholds per source. For example, a
status update older than the agreed threshold should be marked stale
rather than live. The threshold must be chosen based on the operator's
update frequency and documented in the UI.

------------------------------------------------------------------------

## 9. Proposed first-release website scope

### Phase 1 --- National station discovery

1.  Responsive, mobile-first website.
2.  Interactive India map.
3.  Search by state, city, locality, or current map area (with user
    permission for location).
4.  Station list and map view.
5.  Filter by operator.
6.  Filter by connector type.
7.  Filter by AC / DC.
8.  Filter by charging power.
9.  Station detail page / panel.
10. Show address, coordinates, operator, connector information, power,
    and available metadata.
11. Show data source and last-updated timestamp.
12. Directions link to a map/navigation provider.
13. Clear status when live availability is unknown.

### Phase 2 --- Vehicle compatibility

1.  Vehicle make/model/variant selector.
2.  Vehicle master data.
3.  Match vehicle connector to station connector.
4.  Filter by compatible charging power.
5.  Explain why a station is or is not compatible.
6.  Show unknown compatibility separately rather than guessing.

### Phase 3 --- Live operator integrations

1.  Identify CPOs with accessible APIs or OCPI endpoints.
2.  Obtain partner credentials where required.
3.  Integrate one operator at a time.
4.  Normalise location, EVSE, connector, status, and tariff data.
5.  Display source and freshness.
6.  Monitor API failures and stale feeds.

### Phase 4 --- Trip planning and community reliability

1.  EV route planning.
2.  Charging-stop recommendations based on vehicle range and charging
    capability.
3.  Charging cost estimates where tariff data is reliable.
4.  User reports for broken, occupied, inaccessible, or closed stations.
5.  Reviews and reliability score with moderation.
6.  Nearby amenities such as food, restrooms, and hotels, if reliable
    data sources and permissions are available.

### Explicitly out of scope for the first release

-   Starting or stopping a charging session.
-   Processing charging payments.
-   Guaranteeing live availability for every network.
-   Claiming universal integration with all CPOs.
-   Native iOS and Android applications.
-   Unauthorised scraping of operator apps or private APIs.

------------------------------------------------------------------------

## 10. Proposed technical architecture & deployment strategy

A practical initial stack:

  -----------------------------------------------------------------------
  Component               Suggested technology    Target Host
  ----------------------- ----------------------- -----------------------
  Frontend                Next.js / React with    Cloudflare Pages
                          TypeScript              

  Backend                 Python + FastAPI        Render (Free Web Service)

  Database                PostgreSQL + PostGIS    Managed Free-Tier DB Provider
                                                  (e.g. Neon, Aiven, Supabase)

  Map                     MapLibre GL JS /        Free MapLibre tiles /
                          OpenStreetMap           OpenStreetMap

  Background ingestion    Scheduled jobs / worker Import and refresh
                          (Python scripts)        source data

  Version Control         Git + GitHub            GitHub
  -----------------------------------------------------------------------

Suggested high-level deployment architecture:

``` text
                 EV OWNERS
                     |
                     v
             ONE EV INDIA WEBSITE
              (Next.js / React)
                     |
              CLOUDFLARE PAGES
                     |
               HTTPS / API
                     |
               FASTAPI BACKEND
                     |
                  RENDER
                     |
                     v
            POSTGRESQL + POSTGIS
          (Managed Free-Tier DB)
                     |
             EV CHARGING DATABASE
                     |
     +---------------+---------------+
     |               |               |
  BEE DATA       CPO APIs      OTHER SOURCES
```

Design ingestion as separate adapters so a source can be added or
removed without rewriting the application.

### 10.1 Free hosting platform evaluation & initial ₹0 deployment

To validate the product without upfront server costs, we can leverage free hosting tiers across specialized platforms:

- **Cloudflare Pages (Frontend)**: Hosts static/Next.js frontend assets. Unlimited bandwidth, 500 builds/month on free plan, custom domain support with free SSL.
- **Render (Backend)**: Hosts Python FastAPI application. Supports HTTP APIs. *Note limitation*: Free web services sleep after 15 minutes of inactivity (~1 min cold start wake time).
- **Managed PostgreSQL + PostGIS (Database)**: Use a free-tier cloud database provider supporting PostGIS extensions (e.g. Neon, Aiven, Supabase). *Warning*: Do not use Render's built-in free PostgreSQL instance for permanent datasets, as free Render PostgreSQL databases expire after 30 days.
- **MapLibre / OpenStreetMap**: Avoid heavy Google Maps API charges during discovery by using MapLibre with open map tiles.

#### Platform Comparison Matrix

| Platform | Recommended Host For | Free Option | Key Considerations / Limitations |
|---|---|---|---|
| **Cloudflare Pages** | Next.js Frontend | Yes | Highly reliable, fast global CDN, custom domain support. Recommended for Frontend. |
| **Render** | Python FastAPI Backend | Yes | Free backend sleeps after 15 mins inactivity (~60s wake time). Free DB expires in 30 days (avoid for DB). |
| **Vercel** | Next.js Frontend | Yes (Hobby) | Great developer experience, but Hobby plan is strictly restricted to non-commercial use. |
| **Netlify / GitHub Pages** | Alternative Frontend | Yes | Good alternatives for static/frontend hosting. |

#### Zero-Cost Infrastructure Breakdown

| Item | Initial Cost |
|---|---|
| Frontend Hosting (Cloudflare Pages) | ₹0 |
| Backend Hosting (Render) | ₹0 |
| Database (Managed PostgreSQL + PostGIS Free Tier) | ₹0 |
| Source Control (GitHub) | ₹0 |
| Hosting SSL / TLS | ₹0 |
| Map Tiles (MapLibre / OpenStreetMap) | ₹0 |
| **Total Initial Deployment Cost** | **₹0** |

#### Domain Name Strategy
- **Initial Development / Testing**: Use the free platform subdomain (e.g., `oneevindia.pages.dev`).
- **Future Commercial Launch**: Register a custom domain (e.g., `oneevindia.in`, `voltway.in`, `evsetu.in`).

#### Crucial Data Architecture Rule
Since the national EV charging directory will contain 30,000+ station records, **never hardcode or bundle all station records directly into the static frontend bundle**. Maintain the master database separately and serve queries dynamically via FastAPI endpoints (`/api/v1/stations/nearby`, etc.) to keep initial page load small and fast.

------------------------------------------------------------------------

## 11. Suggested database entities

At minimum, consider these tables:

### `operators`

-   `id`
-   `name`
-   `website`
-   `support_url`
-   `api_status` (unknown / public / partner-only / unavailable)
-   `ocpi_support_status`
-   `notes`

### `stations`

-   `id`
-   `name`
-   `operator_id`
-   `address`
-   `city`
-   `state`
-   `postal_code`
-   `latitude`
-   `longitude`
-   `opening_hours`
-   `source_id`
-   `source_record_id`
-   `source_updated_at`
-   `fetched_at`
-   `verified_at`
-   `data_quality_status`

### `evses`

-   `id`
-   `station_id`
-   `operator_evse_id`
-   `status`
-   `max_power_kw`
-   `last_status_update`

### `connectors`

-   `id`
-   `evse_id`
-   `source_connector_type`
-   `normalised_connector_type`
-   `format`
-   `power_type` (AC / DC)
-   `max_voltage`
-   `max_amperage`
-   `max_electric_power_kw`
-   `tariff_id`
-   `status`
-   `last_updated_at`

### `tariffs`

-   `id`
-   `operator_id`
-   `currency`
-   `price_components_json`
-   `source_updated_at`
-   `fetched_at`

### `vehicles`

-   `id`
-   `manufacturer`
-   `model`
-   `model_year`
-   `variant`
-   `vehicle_category`
-   `battery_capacity_kwh`
-   `ac_connector`
-   `ac_max_power_kw`
-   `dc_connector`
-   `dc_max_power_kw`
-   `specification_source_url`
-   `verified_at`

### `data_sources`

-   `id`
-   `name`
-   `source_url`
-   `licence`
-   `terms_url`
-   `refresh_frequency`
-   `last_successful_fetch_at`
-   `notes`

### `station_reports`

-   `id`
-   `station_id`
-   `report_type`
-   `description`
-   `created_at`
-   `moderation_status`

These are starting suggestions. Review the actual source schemas and
OCPI data model before finalising the schema. In particular, model site,
EVSE, and connector as separate levels.

------------------------------------------------------------------------

## 12. API design ideas

Possible internal endpoints:

``` text
GET /api/v1/stations
GET /api/v1/stations/{station_id}
GET /api/v1/stations/nearby?lat={lat}&lon={lon}&radius_km={radius}
GET /api/v1/operators
GET /api/v1/connectors
GET /api/v1/vehicles
GET /api/v1/vehicles/{vehicle_id}/compatible-stations
GET /api/v1/stations/{station_id}/status
GET /api/v1/stations/{station_id}/tariffs
POST /api/v1/stations/{station_id}/reports
```

Support pagination, bounding-box or radius search, filters, and stable
response schemas. Do not expose upstream API keys or partner credentials
to the browser.

------------------------------------------------------------------------

## 13. API and partnership strategy

Not every charging operator provides a public API. Some offer partner
integrations, private APIs, or OCPI access only after commercial
onboarding.

Investigate OCPI 2.2.1 as a common roaming/interoperability protocol.
Relevant modules include: - Locations - EVSEs - Connectors - Tariffs -
Tokens - Sessions - CDRs - Commands

For a public discovery website, prioritise read-only location, EVSE,
connector, status, and tariff information. Session control,
authorisation, payment, and CDR access may require agreements and should
be treated as separate later work.

For each operator, maintain an integration matrix:

  Field                  Meaning
  ---------------------- -------------------------------------------
  Operator               CPO/network name
  Official website       Verified official URL
  Public API docs        Documentation URL or none found
  OCPI version           If confirmed
  Location data          Yes / No / Partner-only / Unknown
  Connector data         Yes / No / Partner-only / Unknown
  Live status            Yes / No / Partner-only / Unknown
  Tariffs                Yes / No / Partner-only / Unknown
  Authentication         API key / OAuth / OCPI credentials / none
  Commercial agreement   Required / not known
  Rate limits            Documented limits
  Terms / licence        Link and permitted use
  Contact                Official developer or partnership channel
  Verification date      Date checked

Never infer API availability from the fact that an operator has a mobile
application. Never reverse-engineer or use private endpoints without
permission.

------------------------------------------------------------------------

## 14. First milestone: build the master database, not the website UI

Before substantial frontend work, the coding agent should:

1.  Inspect the official BEE source and identify the latest downloadable
    station dataset.
2.  Inspect the third-party API and community dataset as separate
    candidate sources.
3.  Inspect VDYUT documentation and test only permitted endpoints.
4.  Record each source's licence, attribution, update date, schema, and
    access restrictions.
5.  Download/import only data that may legally be used.
6.  Preserve original source records and raw files for traceability
    where permitted.
7.  Normalise operator names, station identifiers, connector labels, and
    location fields.
8.  Detect duplicate stations across sources using coordinates, names,
    operator, and source IDs.
9.  Flag missing or suspicious coordinates and invalid power values.
10. Produce a data-quality report:
    -   Total records by source.
    -   Unique stations after deduplication.
    -   Stations with valid coordinates.
    -   Stations with connector data.
    -   Stations with power data.
    -   Stations with tariffs.
    -   Stations with live status.
    -   Records with stale or unknown update timestamps.
11. Create a small sample map only after the data has been inspected.
12. Document all assumptions and unresolved questions.

Do not merge sources blindly. Preserve source provenance and resolve
conflicts using a documented source-priority policy.

------------------------------------------------------------------------

## 15. Important product and legal safeguards

-   Check data licences and terms before importing, caching, displaying,
    or redistributing third-party data.
-   Attribute sources where required.
-   Do not scrape private APIs or bypass authentication.
-   Do not present static data as live.
-   Do not invent connector, tariff, power, or vehicle compatibility
    details.
-   Store timestamps and source provenance.
-   Protect API credentials on the server.
-   Obtain user consent before accessing precise location.
-   Moderate community reports and prevent malicious or misleading
    submissions.
-   Include a way to report incorrect station details.
-   Make it clear that station data may be incomplete and drivers should
    confirm status with the operator before relying on it.

------------------------------------------------------------------------

## 16. Questions the coding agent must resolve before implementation

1.  What is the latest official BEE dataset, and what is its licence?
2.  Is there a currently accessible official EV Yatra data/API feed, and
    what are its access conditions?
3.  Are the third-party API and GitHub dataset actively maintained? What
    are their licences and provenance?
4.  Does VDYUT currently expose the stated fields, and under what terms?
5.  Which operators provide documented public or partner APIs/OCPI
    access?
6.  What is the best low-cost map solution for the expected traffic and
    required features?
7.  Which hosting and database services offer suitable current free
    tiers?
8.  What are the authoritative vehicle specification sources for each
    model and variant?
9.  What deduplication and data freshness rules should be applied?
10. Which features can be delivered without operator partnership?

The agent should return evidence, links, dates checked, and confidence
levels. Do not fill gaps with guesses.

------------------------------------------------------------------------

## 17. Definition of success for the first milestone

The first milestone is complete when we have:

-   A documented and legally usable set of station data sources.
-   A normalised PostgreSQL/PostGIS master database.
-   Source provenance for every imported station.
-   Deduplication and data-quality reports.
-   A connector dictionary.
-   A clearly separated vehicle master-data plan.
-   An operator API integration matrix.
-   A small working map that displays station records and their data
    freshness honestly.

Only after this should we expand into the full website experience.

------------------------------------------------------------------------

## 18. Instruction to the local LLM coding agent

Act as a senior product engineer and data-integration architect.

**Do not immediately generate the complete application.** Start with
source verification and data discovery. Browse official documentation
and repositories where possible. Confirm licences and terms. Produce a
source assessment and a data-quality report before writing ingestion
code.

Work incrementally: 1. Research and source assessment. 2. Data model and
sample records. 3. Import and normalisation pipeline. 4. Deduplication
and quality report. 5. Basic map prototype. 6. Search, filters, and
station details. 7. Vehicle compatibility. 8. Operator API integrations.

Use clean, modular code, environment variables for secrets, tests for
ingestion and normalisation, and a README with setup instructions. Never
commit API keys or credentials.

When a source cannot be verified, mark it `UNKNOWN` and explain what is
needed to verify it. Do not invent data, API endpoints, credentials, or
legal permissions.

------------------------------------------------------------------------

## Reference links

These links were identified during initial discovery and must be
revalidated before implementation:

-   BEE EV charging information:
    https://beeindia.gov.in/show_content.php?lang=1&level=2&lid=67&ls_id=345
-   India EV Charging Stations API:
    https://ev-charging-stations-api.vercel.app/
-   Community dataset:
    https://github.com/reclaimchennai/india-ev-charging-dataset
-   VDYUT map feed: https://vdyut.in/map-feed
-   Ministry of Power guidelines PDF:
    https://avantiscdnprodstorage.blob.core.windows.net/legalupdatedocs/31403/Ministry_of_Power_notified_regarding_Charging_Infrastructure_for_Electric_Vehicles_EV_the_revised_consolidated_Guidelines_Standards_APRIL182024.pdf
-   PIB / EV Yatra background PDF:
    https://static.pib.gov.in/WriteReadData/specificdocs/documents/2024/mar/doc202431317801.pdf
-   IONAGE: https://www.ionage.in/
-   IONAGE developer tools:
    https://www.ionage.in/products/developer-tools
-   ChargeIndia Hub API documentation:
    https://docs.hub.chargeindia.com/api-reference
-   ChargeIndia Hub getting started:
    https://docs.hub.chargeindia.com/getting-started

**End of brief.**
