# Wellbeing Portal

Entrelacs full-stack exercise. Employees answer a wellbeing check-in; HR sees aggregated results for their own organization.

React + TypeScript · FastAPI · PostgreSQL · Docker Compose. All data is synthetic.

Decisions, trade-offs, privacy limitations, time spent and AI usage are in the [pull request](https://github.com/gusraujo/entrelacs-challenge/pull/1).

## Run

Needs only [Docker](https://www.docker.com/products/docker-desktop/).

```bash
docker compose up -d --build
```

- App: http://localhost:8080
- API docs: http://localhost:8000/docs

The first start runs the migrations and loads the seed data. It takes about a minute.
To delete everything and start again: `docker compose down -v`.

## Demo accounts

Password for every account: **`wellbeing-demo`**. It is a local demonstration credential only.

| Email | Role | What it shows |
| --- | --- | --- |
| `marta@lumen.example` | Employee | No check-ins yet: the full flow from the start |
| `lucas@lumen.example` | Employee | A saved draft to resume |
| `ana@lumen.example` | Employee | Three submitted check-ins with answers and score |
| `hr@lumen.example` | HR, Lumen Works | Dashboard with every case in the table below |
| `hr@harbor.example` | HR, Harbor & Pine | The second organization |

Every seeded person and check-in is listed in [`backend/app/seed.py`](backend/app/seed.py).

## HR dashboard

The reporting month is fixed: **November 2026** (`REPORTING_MONTH` in `docker-compose.yml`).

Expected values with the seed data:

| Scope | Eligible | Respondents | Participation | Average |
| --- | --- | --- | --- | --- |
| **Lumen Works** | 14 | 8 | 57.1% | 71.3 |
| Engineering | 7 | 6 | 85.7% | 73.3 |
| Design | 4 | 2 | 50.0% | Insufficient responses |
| Operations | 3 | 0 | 0.0% | Insufficient responses |
| Research | 0 | 0 | No eligible employees | Insufficient responses |
| **Harbor & Pine** | 8 | 6 | 75.0% | 67.2 |
| Sales | 5 | 5 | 100.0% | 70.7 |
| Support | 3 | 1 | 33.3% | Insufficient responses |

The seed includes drafts, repeat check-ins and submissions in October and December, so each rule changes a number above.
A check-in submitted today lands in the current month and does not change this table.

## Tests

Backend, 89 tests (51 unit, 38 integration against a real PostgreSQL):

```bash
docker compose run --rm tests
```

Browser journey on desktop and mobile (needs [Node.js](https://nodejs.org/) and the app running):

```bash
cd frontend
npm ci
npx playwright install chromium
npm run test:e2e
```

| Requirement | Where it is tested |
| --- | --- |
| Access between users, roles and organizations | `backend/tests/integration/test_access_control.py` |
| Scoring and server-side validation | `backend/tests/unit/test_checkin_score.py`, `test_answer_validation.py` |
| Aggregation and the latest-submission rule | `backend/tests/integration/test_hr_report.py` |
| No average under five respondents | `backend/tests/integration/test_hr_report.py`, `backend/tests/unit/test_hr_report_rules.py` |
| Save, resume, submit, no edit after submit | `backend/tests/integration/test_checkins.py` |
| One critical user journey | `frontend/e2e/employee-checkin.spec.ts` |

## Code structure

```
backend/app/
  controllers/    HTTP endpoints
  services/       what the app does
  repositories/   database queries
  domain/         business rules (score, rounding, privacy threshold)
  models/         database tables
  schemas/        API request and response formats
  seed.py         demo data
backend/alembic/  database migrations
frontend/src/
  pages/          screens
  components/     reusable pieces
  services/       API calls and sign-in
  domain/         types and questions
```
