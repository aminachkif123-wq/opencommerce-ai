# Architecture

The browser loads static HTML, CSS and JavaScript from a Python standard-library server. The server uses a fixed loopback binding and allows only local host headers. JSON POST requests have an origin check and a 32 KiB limit.

- `commerce.py`: pure deterministic templates, validation and Decimal calculations.
- `app.py`: local HTTP API, static file allowlist and Ollama adapter.
- `static/`: responsive interface; output is rendered as text, not HTML.
- `tests/`: automated tests for pure functions and HTTP behavior.

API: GET /api/status lists locally installed models. POST /api/run accepts an object with tool, data, ai and model. Responses include output and mode, or error.

There is no database. Form values exist in browser memory until reload. Never expose this development server to the public internet. The app does not authenticate users and cannot guarantee the behavior of third-party models.
