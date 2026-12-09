# Wellbeing Portal

Employees answer a short wellbeing check-in. HR sees the combined results for their organization.
All data is fictional.

## Setup

You only need [Docker](https://www.docker.com/products/docker-desktop/).

```bash
docker compose up -d --build
```

Open **http://localhost:8080**.

The first start creates the database and loads the demo data. It takes about a minute.

## Using the app

Every demo account uses the password **`wellbeing-demo`** (local demo only).

**As an employee**, sign in with `marta@lumen.example`:

1. Click **Start a check-in**.
2. Answer the three questions from 0 to 10. Click **Save progress** to finish later.
3. Click **Submit check-in** to see your score. A submitted check-in can't be changed.

**As HR**, sign in with `hr@lumen.example`:

1. See the average score, respondents and participation for November 2026.
2. Pick a team in the **Team** list.
3. Teams with fewer than 5 responses show "Insufficient responses" instead of an average.

Other accounts:

| Email | Who |
| --- | --- |
| `hr@harbor.example` | HR at the second organization |
| `ana@lumen.example` | Employee with past check-ins |
| `lucas@lumen.example` | Employee with an unfinished check-in |

New check-ins land in the current month, so they don't change the November dashboard.

## Tests

```bash
docker compose run --rm tests
```

Browser test (needs [Node.js](https://nodejs.org/) and the app running):

```bash
cd frontend
npm ci
npx playwright install chromium
npm run test:e2e
```

## Stop or reset

```bash
docker compose down        # stop
docker compose down -v     # stop and delete all data
```

## Code structure

```
backend/app/
  controllers/    HTTP endpoints
  services/       what the app does
  repositories/   database queries
  domain/         business rules (score, rounding, privacy threshold)
  models/         database tables
  schemas/        API request and response formats
frontend/src/
  pages/          screens
  components/     reusable pieces
  services/       API calls and sign-in
  domain/         types and questions
```
