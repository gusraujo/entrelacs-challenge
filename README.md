# Employee & HR Wellbeing Portal

Employees complete a three-question wellbeing check-in. HR users see aggregated results for their own organization.
Built with React + TypeScript, FastAPI and PostgreSQL. All data is synthetic and the score has no clinical meaning.

## Run it

Requires Docker.

```bash
docker compose up -d --build
```

- App: http://localhost:8080
- API: http://localhost:8000/api (OpenAPI docs at http://localhost:8000/docs)

The API applies migrations and loads the demo data on first start. To reload the demo data from scratch:

```bash
docker compose exec api python -m app.seed --reset
```

Ports can be changed with `WEB_PORT` and `API_PORT`, e.g. `WEB_PORT=3000 docker compose up -d`.

## Demo accounts

**Local demonstration only.** Every account uses the password `wellbeing-demo`.

| Account | Role | Organization / team | Good for |
| --- | --- | --- | --- |
| `hr@lumen.example` | HR | Lumen Works | Dashboard with every edge case |
| `hr@harbor.example` | HR | Harbor & Pine | Team with exactly 5 respondents |
| `ana@lumen.example` | Employee | Lumen Works / Engineering | History with repeat check-ins |
| `lucas@lumen.example` | Employee | Lumen Works / Operations | Resuming a partial draft |
| `marta@lumen.example` | Employee | Lumen Works / Operations | Starting from nothing |

Other employees follow the same pattern (`firstname@lumen.example`, `firstname@harbor.example`); see [backend/app/seed.py](backend/app/seed.py).

## Reporting month

The HR dashboard reports on **November 2026** (UTC), set by `REPORTING_MONTH` in `docker-compose.yml`.
Check-ins submitted while trying the app land in the current month, so they show in the employee's history but not on the dashboard.

Expected values from the demo data:

| Scope | Eligible | Respondents | Participation | Average |
| --- | --- | --- | --- | --- |
| Lumen Works | 14 | 8 | 57.1% | 71.3 |
| · Engineering | 7 | 6 | 85.7% | 73.3 |
| · Design | 4 | 2 | 50.0% | Insufficient responses |
| · Operations | 3 | 0 | 0.0% | Insufficient responses |
| · Research | 0 | 0 | No eligible employees | Insufficient responses |
| Harbor & Pine | 8 | 6 | 75.0% | 67.2 |
| · Sales | 5 | 5 | 100.0% | 70.7 |
| · Support | 3 | 1 | 33.3% | Insufficient responses |

The data includes drafts, repeat submissions in the month, a draft newer than a submission, and submissions in October and December, so each aggregation rule changes a visible number.

## Tests

| Suite | What it covers | Command |
| --- | --- | --- |
| Backend unit | Scoring and rounding, answer validation, tokens and passwords, reporting rules | `docker compose run --rm tests pytest tests/unit` |
| Backend integration | Real API on a real Postgres: access control, check-in lifecycle, HR aggregation | `docker compose run --rm tests` (runs unit + integration) |
| End-to-end | Sign in, save a partial check-in, reload, resume, submit, see the score (desktop and mobile) | see below |

Integration tests use their own database (`wellbeing_test`) and refuse to run against any database whose name doesn't end in `_test`.

End-to-end tests run against the Compose stack:

```bash
docker compose up -d --build
cd frontend
npm ci
npx playwright install chromium
npm run test:e2e
```

Unit tests also run without Docker:

```bash
cd backend
python -m venv .venv && .venv/bin/pip install -r requirements-dev.txt   # Windows: .venv\Scripts\pip
.venv/bin/pytest tests/unit
```

## How it fits together

```
backend/app/
  routers/        HTTP only: parse the request, call a service, shape the response
  services/       business rules: checkins.py (employee), hr_report.py (HR aggregates)
  scoring.py      pure arithmetic: score, average, participation
  dependencies.py who is signed in, and which role an endpoint needs
  models.py       tables and the database constraints that back the rules
frontend/src/
  pages/          one file per screen
  components/     check-in form and small UI pieces
  api.ts          every API call in one place
```

## Decisions and assumptions

- **Permissions come from the token's user only.** The token holds just a user id; role, organization and team are read from the database on every request. HR endpoints accept no organization parameter, and a team from another organization returns 404. Another employee's check-in also returns 404, so its existence isn't revealed.
- **The database enforces the important rules too:** one open draft per employee, answers between 0 and 10, submitted check-ins complete, and an employee's team belonging to their organization.
- **Submitting is one conditional `UPDATE … WHERE status = 'draft'`.** The final answers travel with the submit request, so what is stored is exactly what the employee saw. A second submit (double click, retry, second tab) gets 409 instead of creating a duplicate.
- **Rounding is half-up**, using `Decimal`. Python's `round()` rounds halves to even, which would show Lumen Works as 71.2 instead of 71.3.
- **The HR average is the mean of each respondent's rounded score.** The specification doesn't say whether to average rounded or raw scores; rounded scores are what employees see.
- **HR users are not eligible employees** and never count in participation.
- **Answers are radio buttons, not sliders.** A slider always has a value, so it can't represent "not answered yet", and native radios give keyboard support for free.
- **Saving a draft is explicit** ("Save progress"), and unsaved answers stay on screen if saving fails. Leaving the page with unsaved changes asks for confirmation.
- **The token is kept in `sessionStorage`**, a deliberate simplification. An httpOnly cookie would protect it better against XSS but needs CSRF handling.

## Known limitations

- The reporting month is fixed by configuration; there is no month selector (as allowed).
- No rate limiting on sign-in, and no token revocation; tokens expire after 8 hours.
- Unsaved answers survive a failed save but not closing the browser tab.
- Small-group suppression alone doesn't prevent every inference; see the pull request for details.
