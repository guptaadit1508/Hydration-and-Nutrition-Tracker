# HydroNutri AI

AI-powered nutrition and hydration tracking dashboard with glassmorphism UI, Chart.js analytics, and personalized AI recommendations.

## Run & Operate

- **Flask app:** `python3 artifacts/hydronutri-ai/app.py` (port 5000)
- `pnpm --filter @workspace/api-server run dev` — run the Node.js API server (port 8080)
- `pnpm run typecheck` — full typecheck across all packages
- `pnpm run build` — typecheck + build all packages

## Stack

- **Backend:** Python 3.11 + Flask + Flask-SQLAlchemy
- **Database:** SQLite (via SQLAlchemy ORM)
- **Frontend:** Jinja2 templates + Bootstrap concepts + Chart.js 4
- **Styling:** Custom CSS — glassmorphism, purple/blue gradients, dark/light mode
- **pnpm workspaces:** Node.js 24, TypeScript 5.9
- **Node API:** Express 5 (separate API server)

## Where things live

- `artifacts/hydronutri-ai/app.py` — Main Flask app: routes, models, AI recommendations, food parser
- `artifacts/hydronutri-ai/static/css/style.css` — All glassmorphism, dark mode, animation styles
- `artifacts/hydronutri-ai/static/js/main.js` — Dark mode toggle, counter animations, notifications, sidebar
- `artifacts/hydronutri-ai/templates/` — Jinja2 templates (base, dashboard, nutrition, hydration, analytics, settings)
- `artifacts/hydronutri-ai/hydronutri.db` — SQLite database (auto-created on first run)

## Architecture decisions

- Flask + SQLite for zero-config local DB — no external services required
- Jinja2 server-side rendering for instant page loads; Chart.js fetches data via Flask JSON endpoints
- Food parser uses a 40+ item dictionary for natural language input like "2 eggs, rice, milk"
- AI recommendations are generated server-side from calorie/hydration ratios on every page load
- Dark/light mode persisted in localStorage; theme toggle in sidebar and settings page
- Demo data seeded automatically on first run for immediate visual impact

## Product

- **Dashboard:** Live stats cards (calories, water, protein, fat), AI recommendation cards, weekly trend chart (line), activity feed, daily goal progress bars
- **Nutrition:** Natural language food logging ("2 eggs, rice, milk"), macro breakdown pie chart, today's meal table with delete, food database hints
- **Hydration:** Quick-add water buttons (150/250/350/500ml), animated water circle visual, hydration tips
- **Analytics:** Bar chart (7-day calories), doughnut (macros), line chart (7-day water), monthly 4-week bar chart, analytics summary cards
- **Settings:** Profile form (name, age, weight, height, activity level), calorie/water goals, live BMR calculator, dark/light mode toggle

## User preferences

_Populate as you build — explicit user instructions worth remembering across sessions._

## Gotchas

- Flask app must be started before the SQLite DB is accessible (auto-created on `with app.app_context()`)
- Demo data only seeds when the DB is empty; delete `hydronutri.db` to reset
- Port 5000 is used by Flask; the Node.js API server uses port 8080
- The `from_json` Jinja2 filter is registered in `app.py` — required by `analytics.html`
- Always restart the Flask workflow after editing `app.py`

## Pointers

- See the `pnpm-workspace` skill for workspace structure, TypeScript setup, and package details
