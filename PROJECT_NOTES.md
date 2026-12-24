# MonsoonCover Shared Project Notes

**Purpose:** This is the shared, human-readable project notebook for decisions, ideas, progress, implementation records and contributor notes.

**Authority:** `MONSOONCOVER_SPEC.md` remains the single source of truth for product and business behavior. This notebook cannot override it. If a note conflicts with the specification, the specification wins and the conflict must be recorded for review.

## How this notebook is maintained

- When Mihir says **“add this to notes”** or **“add this information”**, append the information to the most appropriate section of this file.
- When Mihir says **“add this to special”**, **“add this to special notes”**, or equivalent wording, append the information to the final **Special Notes** section.
- When a name is supplied, such as **“add this to notes under <name>”**, attribute the entry to that person.
- When no name is supplied, attribute a user-requested note to **Mihirbhati18 (Mihir)**.
- Use an ISO date (`YYYY-MM-DD`) and identify the author on every entry.
- Append new information instead of silently rewriting a contributor's history.
- If an earlier note is wrong, add a dated correction and link it to the original entry.
- Separate confirmed decisions from suggestions and unfinished ideas.
- Never store passwords, API keys, access tokens, private customer data or other secrets here.
- Feature records are added only after implementation begins. Planned work must be marked `PLANNED`, not `IMPLEMENTED`.
- Important additions should link to the relevant files, issue, branch or pull request.

## Status vocabulary

- `IDEA` — suggested but not reviewed.
- `PROPOSED` — documented for review.
- `APPROVED` — accepted direction; implementation may not have started.
- `IN PROGRESS` — currently being implemented.
- `IMPLEMENTED` — added to the repository and locally verified.
- `IN REVIEW` — submitted for review or awaiting merge.
- `MERGED` — merged into the protected main branch.
- `BLOCKED` — cannot proceed until a recorded dependency or decision is resolved.
- `REJECTED` — considered and intentionally not selected.

## Project snapshot

### 2026-09-02 — Repository and collaboration foundation

**Author:** Mihirbhati18  
**Status:** `IMPLEMENTED` / partially `IN REVIEW`

- Public repository: <https://github.com/Mihirbhati18/monsooncover>
- The repository has a protected `main` branch and a pull-request review workflow.
- `Mihirbhati18` is the current code owner.
- Contributor guidance and a pull-request template are present.
- The Phase 0 evidence foundation is in Pull Request #2 and is not treated as merged until GitHub confirms it: <https://github.com/Mihirbhati18/monsooncover/pull/2>

### 2026-09-02 — Single source of truth

**Author:** Mihirbhati18  
**Status:** `IMPLEMENTED`

- `MONSOONCOVER_SPEC.md` contains the frozen product and build specification.
- All product, workflow, evidence, classification and role behavior must remain consistent with the specification.

### 2026-09-02 — Frontend design and technical planning

**Author:** Mihirbhati18  
**Status:** `APPROVED`; not implemented

- The frontend direction is documented in `docs/FRONTEND_PLAN.md`.
- The intended experience is a premium climate-fintech command center using deep navy, monsoon blue, restrained warning colors, selective glass and strong numerical hierarchy.
- The plan actively evaluates:
  - `paper-design/liquid-logo`
  - `ruucm/shadergradient`
  - `dashersw/liquid-glass-js`
  - `pmndrs/react-three-fiber`
- Paper Design's source will not be copied because its repository uses the PolyForm Shield license. Its visual language will be recreated with an original treatment and permissively licensed tooling.
- ShaderGradient is proposed for the login/landing treatment and dashboard hero.
- React Three Fiber is proposed only for climate exposure and historical event replay.
- Liquid-glass principles will be adapted into a lightweight React component with a normal CSS fallback; the vanilla repository will not be installed directly.
- A maximum of one WebGL canvas is allowed per screen.
- The complete application must work without WebGL and with reduced motion.
- No React application, frontend packages or visual effects have been implemented yet.

## Decisions

Use this section for decisions that affect project direction.

### Decision template

#### YYYY-MM-DD — Decision title

**Author:** Contributor name  
**Status:** `PROPOSED` or `APPROVED`  
**Context:** Why the decision was needed.  
**Decision:** What was selected.  
**Reasoning:** Why it was selected.  
**Consequences:** What this enables, restricts or postpones.  
**Related files/PRs:** Links or paths.

### 2026-09-02 — The specification remains authoritative

**Author:** Mihirbhati18  
**Status:** `APPROVED`  
**Context:** Multiple contributors may work on the project.  
**Decision:** `MONSOONCOVER_SPEC.md` is the single source of truth. This notebook records history and context but cannot change business rules by itself.  
**Consequences:** Any proposed product-rule change must first be explicitly reviewed and reflected in the specification.

### 2026-09-02 — Frontend remains React, TypeScript and Vite

**Author:** Mihirbhati18  
**Status:** `APPROVED`  
**Context:** The reference projects use different architectures, including Next.js.  
**Decision:** MonsoonCover will remain React + TypeScript + Vite and will not migrate to Next.js.  
**Consequences:** Reference techniques may be adapted only when compatible with the approved stack and licensing rules.  
**Related files:** `docs/FRONTEND_PLAN.md`

## Feature and working register

This section explains every feature after work begins: what was added, why it exists, how it works, which technologies it uses, its business logic boundaries and how it was verified.

### Feature record template

#### Feature: Name

**Status:** `IN PROGRESS`, `IMPLEMENTED`, `IN REVIEW` or `MERGED`  
**Added by:** Contributor name  
**Date:** YYYY-MM-DD  
**Purpose:** The problem or user need addressed.  
**User experience:** What the user sees and can do.  
**How it works:** Plain-language working description.  
**Technology used:** Frameworks, packages and services.  
**Logic and data flow:** Inputs, transformations, decisions, adapters and outputs.  
**Business boundaries:** Roles and actions the feature must not perform.  
**Data classification:** Where `REAL`, `DERIVED`, `SIMULATED` and demo labels appear.  
**Files changed:** Relevant paths.  
**Configuration:** Required non-secret environment variable names or setup steps.  
**Testing performed:** Automated and manual verification.  
**Fallbacks and accessibility:** Reduced motion, WebGL failure, keyboard and screen-reader behavior.  
**Known limitations:** Deliberately unfinished or unsupported behavior.  
**Related issue/branch/PR:** Links.  
**Last updated by:** Contributor name and date.

### Feature: Protected collaboration workflow

**Status:** `IMPLEMENTED`  
**Added by:** Mihirbhati18  
**Date:** 2026-09-02  
**Purpose:** Allow friends to contribute safely through branches and pull requests without uncontrolled changes to `main`.  
**User experience:** Contributors create branches and pull requests; the repository owner reviews changes before merging.  
**How it works:** GitHub branch protection, code ownership and pull-request guidance define the review path.  
**Technology used:** Git, GitHub, CODEOWNERS and GitHub branch protection.  
**Logic and data flow:** Contributor branch → pull request → review/checks → approved merge into `main`.  
**Business boundaries:** Repository approval is technical governance and does not constitute insurer approval, lender posting or reconciliation.  
**Files changed:** `.github/CODEOWNERS`, `.github/pull_request_template.md`, `CONTRIBUTING.md`, `.gitignore`.  
**Testing performed:** Repository initialization and initial push were completed; branch protection was configured.  
**Known limitations:** Owner-authored pull requests cannot satisfy their own required approval. The team may need a second eligible code owner or an explicit admin merge for those pull requests.  
**Related repository:** <https://github.com/Mihirbhati18/monsooncover>  
**Last updated by:** Mihirbhati18 — 2026-09-02.

### Feature: Frontend command center

**Status:** `APPROVED`; implementation not started  
**Added by:** Not applicable yet  
**Date:** 2026-09-02  
**Purpose:** Provide role-accurate lender, insurer, borrower and administrative experiences.  
**Current record:** This is a planned feature only. Its intended screens, components, technologies, fallbacks and performance rules are documented in `docs/FRONTEND_PLAN.md`. A complete implementation record must replace or extend this entry when development begins.  
**Business boundaries:** `TRIGGER_CANDIDATE` is not approval; insurer decisions, lender posting and reconciliation remain separate actions.  
**Related files:** `MONSOONCOVER_SPEC.md`, `docs/FRONTEND_PLAN.md`.

### Feature: Portfolio geography map and exposure chart

**Status:** `IMPLEMENTED`  
**Added by:** Mihirbhati18  
**Date:** 2026-09-03  
**Purpose:** Begin `docs/FRONTEND_PLAN.md` phase 5 (Recharts and Leaflet) so Portfolio and Climate Risk show real geographic and exposure visualizations instead of static placeholder cards.  
**User experience:** Portfolio and Climate Risk pages show a dark-themed Leaflet map with city-level circle markers colored by illustrative risk band, a legend, and popups with borrower summary. Climate Risk's concentration profile now uses a Recharts horizontal bar chart instead of manual CSS bars.  
**How it works:** `PortfolioMap` (react-leaflet, standard OpenStreetMap raster tiles with a CSS dark-mode filter, no API key or proprietary provider) and `ExposureBarChart` (Recharts) are shared components under `src/components/finance/`. Demo borrower fixtures in `demoPortfolio.ts` gained city-level `latitude`/`longitude` fields.  
**Technology used:** `leaflet`, `react-leaflet`, `recharts` (all pre-approved in `docs/FRONTEND_PLAN.md` §9).  
**Business boundaries:** Purely presentational; map/chart do not compute or imply credit, pricing, or trigger decisions. All values remain labelled `SIMULATED`.  
**Data classification:** `SIMULATED` throughout; markers use city-level coordinates only, never precise borrower addresses.  
**Files changed:** `frontend/src/components/finance/PortfolioMap.tsx`, `frontend/src/components/finance/ExposureBarChart.tsx`, `frontend/src/routes/PortfolioPage.tsx`, `frontend/src/routes/ClimateRiskPage.tsx`, `frontend/src/features/portfolio/demoPortfolio.ts`, `frontend/src/index.css`, `frontend/src/test/setup.ts`.  
**Testing performed:** `npm run typecheck`, `npm run test` (17/17 passing), `npm run build`, `npm run lint` all clean; manually verified in a running browser (map tiles, markers, popups, bar chart all render with no console errors).  
**Fallbacks and accessibility:** Under `jsdom` (component tests), `PortfolioMap` renders a static list instead of mounting Leaflet, since jsdom cannot provide real layout/`ResizeObserver` — same jsdom-guard pattern already used by `LiquidWeatherCanvas`. A `ResizeObserver` polyfill was added to `test/setup.ts` for Recharts' `ResponsiveContainer`.  
**Known limitations:** Production bundle grew to ~823KB (~241KB gzip) after adding `leaflet` + `recharts`; route-level lazy-loading (per plan §10) was deliberately deferred rather than risk breaking the existing synchronous test assertions — flagged as follow-up. R3F climate-exposure/event-replay scenes, the `GlassSurface` component system, and ShaderGradient hero remain unimplemented (plan phases 6–8).  
**Related repository:** <https://github.com/Mihirbhati18/monsooncover>, commit `9f2dad4` on `main` (pushed directly per Mihir's instruction, bypassing the usual branch-protection PR workflow to avoid losing work mid-session).  
**Last updated by:** Mihirbhati18 — 2026-09-03.

### Feature: GlassSurface component system

**Status:** `IMPLEMENTED`  
**Added by:** Mihirbhati18  
**Date:** 2026-09-03  
**Purpose:** Deliver `docs/FRONTEND_PLAN.md` phase 6 — a reusable, lightweight React glass system replacing the ad-hoc `.metric-glass` CSS class, so glass is applied deliberately rather than copied per screen.  
**User experience:** Selected high-priority surfaces render as tinted frosted panels with a soft rim glow; everything else stays solid navy, keeping tables and controls maximally readable.  
**How it works:** `.metric-glass` was generalized into `.glass-surface`, whose rim and edge colors come from CSS custom properties, giving tint variants `cyan`, `amber`, `teal`, `danger` and `neutral`. `GlassSurface` wraps it in React and takes an `as` prop (`div`/`article`/`section`) so existing semantic markup is preserved.  
**Technology used:** CSS custom properties, `backdrop-filter`, React. No new dependencies; this is an original treatment of the edge/rim/tint parameter model, not code from `liquid-glass-js`.  
**Logic and data flow:** Purely presentational. The component takes no business data and performs no calculation.  
**Business boundaries:** Glass is deliberately excluded from insurer decision controls, borrower consent, data tables, evidence and audit records, per plan §7.  
**Placement (plan §6):** Dashboard and admin KPI cards, policy summary, trigger status summary and candidate alert, reconciliation exception alert, borrower coverage summary. Nothing else.  
**Files changed:** `frontend/src/visuals/glass/GlassSurface.tsx`, `frontend/src/index.css`, and the `OverviewPage`, `AdminPage`, `PoliciesPage`, `EventsTriggersPage`, `ReconciliationPage` and `BorrowerExperiencePage` routes.  
**Testing performed:** `npm run typecheck`, `npm run lint`, `npm run test` (17/17), `npm run build` all clean; each tint verified in a running browser with no console errors.  
**Fallbacks and accessibility:** An `@supports` block falls back to opaque navy panels where `backdrop-filter` is unsupported, satisfying plan §10. Text sits on solid tinted backgrounds rather than over imagery, so contrast is preserved.  
**Known limitations:** Bundle size unchanged (CSS only). Plan phases 7 (ShaderGradient hero) and 8 (R3F climate-exposure and event-replay scenes) remain unimplemented.  
**Related repository:** commit `2b2d82a` on `main`.  
**Last updated by:** Mihirbhati18 — 2026-09-03.

### Feature: Accessibility contract tests and bundle code-splitting

**Status:** `IMPLEMENTED`  
**Added by:** Mihirbhati18  
**Date:** 2026-09-03  
**Purpose:** Begin plan phase 9 (accessibility and fallback verification) and satisfy the plan §10 lazy-loading rule, which the phase 5 map/chart work had left outstanding.  
**User experience:** No visible change, except that the map and chart now show a brief accessible loading skeleton on first visit while their code chunk downloads.  
**How it works:** A new `accessibility.test.tsx` asserts the plan §10 contract across all eleven routes — exactly one `main` landmark and one `h1` each, a skip link targeting `#main-content`, the persistent demo disclosure, accessible names on every filter control, and `aria-hidden` on the decorative weather canvas. It also locks the specification's role boundaries (borrower and admin roles never expose lender navigation or insurer decision controls) and covers the `GlassSurface` tint/semantics contract and the `PortfolioMap` static fallback. Separately, `lazyVisuals.tsx` wraps `PortfolioMap` and `ExposureBarChart` in `React.lazy` + `Suspense`.  
**Technology used:** Existing Vitest and Testing Library only — no new dependencies, since the plan §9 testing packages (`playwright`, `@axe-core/playwright`) are proposals that still need agreement before installation.  
**Business boundaries:** Tests assert role separation; they do not encode or alter any business rule.  
**Files changed:** `frontend/src/accessibility.test.tsx`, `frontend/src/components/finance/lazyVisuals.tsx`, `frontend/src/routes/PortfolioPage.tsx`, `frontend/src/routes/ClimateRiskPage.tsx`.  
**Testing performed:** 48 tests passing, up from 17. `typecheck`, `lint` and `build` clean; lazy chunks verified loading correctly in a running browser.  
**Measured result:** Initial JS fell from 823 kB (241 kB gzip) to 310 kB (91 kB gzip) — a 62% reduction in initial download — with `PortfolioMap` (155 kB) and `ExposureBarChart` (358 kB) now separate on-demand chunks. The 500 kB chunk warning is resolved.  
**Known limitations:** Accessibility checks are jsdom-based assertions, not a full axe audit; real WebGL-failure and cross-viewport responsive testing (rest of phase 9) and visual regression (phase 10) still need a browser-driving test tool. Plan phases 7 (ShaderGradient hero) and 8 (R3F scenes) remain unimplemented and would require dependencies not yet agreed.  
**Related repository:** commits `611b84c` and `76929ac` on `main`.  
**Last updated by:** Mihirbhati18 — 2026-09-03.

### Feature: Backend foundation (spec Phase 2)

**Status:** `IN PROGRESS` — foundation only; Phases 3-4 (the actual climate/policy/trigger pipeline and insurer/lender sandboxes) are not started.  
**Added by:** Mihirbhati18  
**Date:** 2026-09-03  
**Purpose:** Until this commit, the repository contained a frontend only, with every screen driven by hardcoded fixtures. Nothing computed, decided, posted, or reconciled anything. This starts the real backend the spec's Definition of MVP Done (§25) actually requires.  
**How it works:** FastAPI app at `backend/`, structured exactly per spec §21 (`app/api`, `app/core`, `app/models`, `app/schemas`, `app/modules`). SQLAlchemy 2.x models, Alembic migrations, JWT auth with bcrypt password hashing, and role-based access control using the same four roles as the frontend (`lender`/`insurer`/`borrower`/`admin`).  
**Technology used:** Exactly the frozen stack from spec §11.2 — FastAPI, Pydantic, PostgreSQL (via `psycopg`), SQLAlchemy 2.x, Alembic, PyJWT, bcrypt, pytest. No deviation.  
**Logic and data flow:** `POST /api/v1/auth/login` → JWT → RBAC-guarded `borrowers`/`loans` CRUD. Every mutation calls `record_audit_event()` (the only function that writes to `audit_events` — no update/delete path exists anywhere in the codebase). `IdempotencyRecord` has a database `UniqueConstraint` on `(scope, idempotency_key)`; a replayed key returns the originally stored response rather than repeating the effect, per spec §13.  
**Business boundaries:** This layer only registers borrowers/loans and authenticates users. It does not assess risk, match policy, evaluate triggers, or move money — those are Phases 3-4, not built yet.  
**Data classification:** Seeded records are `SIMULATED`; audit events carry an explicit `classification` field on every row, matching spec §15.2 exactly (field names copied verbatim from the spec).  
**Files changed:** New `backend/` tree (55 files) plus root `.env.example` and `docker-compose.yml`. See `backend/README.md` for the full file map and run instructions.  
**Configuration:** `backend/.env` (copy from root `.env.example`) — `DATABASE_URL`, `JWT_SECRET_KEY`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `CORS_ORIGINS`. No secret values are committed.  
**Testing performed:** 25 pytest tests (auth, RBAC, borrowers, loans, audit append-only contract, idempotency duplicate rejection) — all passing. Also verified live: ran the actual server, ran `scripts/seed_demo.py` against it, and hit `/health`, `/auth/login`, `/auth/me`, `/borrowers`, `/loans` over real HTTP, including confirming a 403 for a borrower role calling lender endpoints and a 401 with no token. Confirmed the seed script is idempotent by running it twice and checking the borrower count stayed at 1.  
**Known limitations — read before extending this:** No PostgreSQL server is available in the current dev environment, so **the automated test suite runs against SQLite**, not the frozen PostgreSQL choice from spec §11.2. Every model deliberately uses portable SQLAlchemy types for this reason. The application's actual `DATABASE_URL` default is still PostgreSQL, and `docker-compose.yml` is provided to run real Postgres locally — spec §22 Phase 6 requires an offline rehearsal against the real stack before this is demo-ready, not just a green SQLite test run. Whoever has Postgres/Docker locally should run `alembic upgrade head` against real Postgres at least once and re-run the manual curl checks in the commit message before trusting this in a live demo.  
**Related repository:** commit `781565a` on `main`.  
**Last updated by:** Mihirbhati18 — 2026-09-03.

### Feature: Trigger engine and the complete settlement chain (spec Phases 3-4)

**Status:** `IMPLEMENTED` at the service layer; **not yet exposed through any API route**, so the frontend still runs on hardcoded fixtures.  
**Added by:** Mihirbhati18  
**Date:** 2026-09-03  
**Purpose:** Make the specification §25 chain actually execute. Before this, `184 mm` and `TRIGGER_CANDIDATE` existed only as static text in a React screen.  
**How it works:** `data/historical/raw/surat_rainfall_2026.csv` (checksummed, with a §6.4 manifest) → `HistoricalCSVProvider` walks records through `RAW → NORMALIZED → VALIDATED → VERIFIED_REFERENCE_DATA` → the deterministic Trigger Engine evaluates them against the immutable accepted policy snapshot → `SandboxInsurerAdapter` holds the candidate at `PENDING` for a human decision → payout → `SandboxLenderAdapter` posting → reconciliation → correlation-linked audit trail.  
**Key design decisions worth preserving:**
- `TriggerOutcome` has **no** `CLAIM_APPROVED` member. §7.3's rule is enforced by the type system, not by convention, so the engine cannot express approval even by accident.
- The Trigger Engine is pure and performs no side effects — it cannot submit, approve, pay or post.
- Eligibility is checked twice, independently: once during ingestion and again in the engine. The duplication is deliberate so a bug in one layer cannot admit bad data into a settlement decision alone.
- A dataset failing its manifest checksum **raises and stops the pipeline** rather than warning and continuing.
- §10.4 transition invariants are raised errors, not comments: a payout before insurer approval, or a posting before a payout, is impossible to produce by calling the functions in the wrong order.
- Reconciliation mismatches preserve both source amounts and open an `ExceptionCase`; source records are never overwritten to force agreement (§14).  
**Data classification — read this before demoing:** the rainfall dataset is **`SIMULATED`**, not `REAL`, and its manifest says so explicitly. It is a synthetic fixture generated in-repository, not observation data from any meteorological agency. Replacing it with a registered public dataset (and updating the manifest's source fields and checksum) is what would make it `REAL` under §4. Do not describe it as real data to judges.  
**Files changed:** `backend/app/models/{climate,policy,trigger,settlement}.py`, `backend/app/modules/trigger_engine/engine.py`, `backend/app/modules/settlement/orchestrator.py`, `backend/app/adapters/{climate,insurer,lender}/`, `backend/scripts/run_demo_chain.py`, `data/historical/raw/`, `data/manifests/`.  
**Testing performed:** 40 new tests (65 backend total, all passing) covering threshold bands including the exact-strike boundary, every §6.5 exclusion rule, determinism under reordered input, checksum tamper detection, refusal to substitute a non-authorized provider even when its data would satisfy the rule, all four transition invariants, and idempotent replay at submission/payout/posting. Verified live via `python -m scripts.run_demo_chain`: 184.0 mm → `TRIGGER_CANDIDATE` → insurer approves ₹40,000 → balance 840,000 → 800,000 → `RECONCILED`, replay changes nothing, 5 audit events on one correlation ID.  
**Known limitations:** No API routes expose any of this yet — wiring the frontend to it is the next step, and there is still no shared API contract between frontend and backend, so their types will drift. Risk Engine, policy matching and evidence gates (rest of Phase 3) are not built. Migrations are still only verified against SQLite, not PostgreSQL.  
**Related repository:** commits `42f21fb` and `12a9461` on `main`.  
**Last updated by:** Mihirbhati18 — 2026-09-03.

### Feature: Pricing estimate

**Status:** `IMPLEMENTED`  
**Added by:** Mihirbhati18  
**Date:** 2026-12-25  
**Purpose:** Show the trade-off between premium, floods caught and payouts with no listed flood.  
**Business boundaries:** Spec §8.4 excludes actuarial pricing and §7.1 stops the Risk Engine setting a price. This is a separate, read-only estimate that is labelled as not a quote and never changes a policy, loan or claim.  
**Related files:** `docs/PRICING.md`, `backend/app/modules/pricing/`, `frontend/src/routes/PricingPage.tsx`.

## General notes

Add short facts, reminders and project information here when they do not require a full decision or feature record.

### Note template

#### YYYY-MM-DD — Note title

**Author:** Contributor name  
**Type:** Fact, reminder, question, suggestion or correction  
**Status:** Optional status  
**Note:** Information being recorded.  
**Related files/links:** Optional paths or links.

## Open questions

Questions stay here until resolved. When resolved, add a dated resolution rather than deleting the question.

### Question template

#### YYYY-MM-DD — Question

**Asked by:** Contributor name  
**Owner:** Person responsible for resolving it  
**Status:** `OPEN`, `BLOCKED` or `RESOLVED`  
**Context:** Relevant information.  
**Resolution:** Added when known.  
**Related decision:** Link to a decision entry if applicable.

## Contributor journals

Contributors may add personal working notes under their own names. Shared decisions and completed features must still be copied into the appropriate shared sections above.

### Mihirbhati18 (Mihir)

Add dated entries below this line.


#### 2026-09-02 — Notebook created

- Created the shared note structure.
- Recorded the existing repository foundation and frontend plan.
- Added templates for decisions, features, general notes, questions and named contributor journals.

### New contributor template

Copy the following section and replace the name:

```markdown
### Contributor name

#### YYYY-MM-DD — Entry title

- Note or progress update.
- Related file, issue, branch or pull request.
```

## Special Notes

Use this final section for information that Mihir explicitly asks to add to “special” or “special notes.” Keep this section at the end of the notebook.

### Special note template

#### YYYY-MM-DD — Special note title

**Author:** Contributor name  
**Status:** Applicable status  
**Note:** Information being recorded.  
**Related files/links:** Optional paths or links.
