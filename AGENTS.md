# tripwire-awareness-dashboard

Tripwire: situational-awareness dashboard on GDELT 2.0 Events. A worker ingests every 15 minutes, keeps located conflict/unrest events, groups them into mission categories, flags country spikes and scores event quality; Streamlit + pydeck show the map.

## Commands
- Setup (needs Docker Desktop, uv, make): `cp .env.example .env`, `make up` (Postgres on 5434, worker, dashboard on 8501), `make migrate`, `make backfill DAYS=7`
- Dev dashboard from the working copy: `docker compose stop app`, then `make app` (same port 8501)
- Other: `make ingest`, `make spikes`, `make train`, `make score`, `make evaluate`
- Check: `make lint` and `make test` (DB tests skip without `TEST_DATABASE_URL`; CI runs them against Postgres 16)

## Map
| Path | What lives there |
|---|---|
| `tripwire/gdelt/` | 61-column schema, fetch (+ md5 check), parse, relevance filter, CAMEO root -> mission category |
| `tripwire/` | ingest, backfill, spikes, retention, labeling, evaluate, queries, config (env -> settings), db (incl. `migrate`) |
| `tripwire/quality/` | event-quality classifier: features, train, score |
| `app/Home.py`, `app/pages/Label.py` | dashboard; local-only labeling page |
| `worker/run.py` | 15-minute ingest loop, daily spikes, retention cleanup |
| `db/migrations/` | numbered `.sql` files applied in order |
| `deploy/start.sh` | one image; `SERVICE=app` or `SERVICE=worker` picks the process (Railway) |
| `docs/` | `decisions.md` (read before changing design), `data_notes.md`, `gdelt_schema.md`, `spike_audit_checklist.md`, `deploy_railway.md` |

## Non-obvious facts
- GDELT export files are tab-delimited, no header, 61 columns, despite the `.CSV` name. Read every column as a string, then cast; empty strings become NULL. CAMEO codes stay strings ("014" must not become 14).
- Country codes are FIPS 10-4, not ISO.
- `DATEADDED` is `YYYYMMDDHHMMSS` UTC; `Day` is the event date. The DB stores UTC; convert only for display.
- Newest file: first line of `http://data.gdeltproject.org/gdeltv2/lastupdate.txt` (`<size> <md5> <url>`). Live polling is one request per 15 minutes; backfill throttles and skips files already in `ingest_files`.
- `GlobalEventID` is the primary key; upserts are idempotent (`ON CONFLICT DO UPDATE`).
- The worker must never crash on one bad file: record the error in `ingest_files` and move on.
- Spikes use a robust z-score (median/MAD) and need 58 days of history; MAD = 0 is a handled case, keep it covered.
- Retention never deletes hand-labeled events (they are the classifier's training data).
- Never fetch or store article text: store `SOURCEURL` and link out. GDELT attribution linking https://www.gdeltproject.org/ must stay in the app footer and README.
- `ENABLE_LABELING=1` writes to the database. Never set it on a public host.
- Schema changes go in a new numbered migration; never edit an applied one. Parameterized SQL only (psycopg 3, no ORM).
- Models: fixed seed, metrics JSON saved next to the model, metrics only from held-out data.
- Tests use small fixtures in `tests/fixtures/` and no network.
- Keep the Makefile and this Commands list in sync.
