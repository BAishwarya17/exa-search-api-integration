# Exa Search API Integration

A lightweight Python REST API that integrates the Exa Search API into a backend service. Built as a personal engineering portfolio project to demonstrate API integration, defensive input handling, automated testing, and practical service design.

## Project overview

The application exposes a simple search endpoint that forwards validated queries to Exa, then returns a focused response containing result titles, URLs, and highlights. The goal is to make an external search API easier for another application to consume while handling authentication, failure conditions, and basic operational concerns at the service boundary.

**Project status:** Locally tested portfolio prototype. Exa requests are mocked in the automated tests; live Exa API integration and production deployment have not been verified. The project has not been used by external customers.

## Features

- **Search endpoint:** `POST /search` accepts a query and configurable result limit.
- **Request validation:** Pydantic validates query length (3–300 characters) and result count (1–10).
- **Client authentication:** A client API key is checked before forwarding requests.
- **Exa integration:** Forwards requests to Exa's Search API and normalizes selected response fields.
- **Failure handling:** Configured upstream timeouts, limited retries on timeouts and server errors, and sanitized HTTP error responses.
- **Basic rate limiting:** Per-key, in-memory request limits for the local demo.
- **Health check:** `GET /health` returns service readiness at a basic level.
- **Tests:** pytest tests cover the health route, denied unauthenticated requests, invalid input, and a successful mocked search.
- **Container configuration:** Dockerfile for reproducible packaging.

## Technology stack

| Component | Technology |
| --- | --- |
| Language | Python 3.12 |
| API framework | FastAPI and Pydantic |
| HTTP client | httpx |
| External service | Exa Search API |
| Automated testing | pytest and FastAPI TestClient |
| Container packaging | Docker |

## Architecture

1. A caller submits a JSON query to the FastAPI search route with a client API key.
2. The service authenticates the caller, validates the payload, and applies a local request limit.
3. The service calls the Exa Search API with a server-side credential.
4. The response is filtered to a stable, compact structure: title, URL and highlights.
5. The caller receives the search results or a controlled error response.

This is a small API integration layer, not a search index, data warehouse, or agent framework.

## Repository structure

| File | Purpose |
| --- | --- |
| `app.py` | API routes, validation, upstream integration and error handling |
| `test_app.py` | Tests with a mocked upstream Exa response |
| `requirements.txt` | Application and test dependencies |
| `Dockerfile` | Container packaging and startup command |
| `.gitignore` | Excludes environment files and local Python artifacts |
| `README.md` | Setup instructions and architecture notes |

## Run locally

**Prerequisites:** Python 3.12 and pip. A valid Exa API key is needed for live searches, but not for the mocked tests.

1. Clone the repository and open its project directory.
2. Create a virtual environment and activate it.
3. Install the packages in `requirements.txt`.
4. Configure environment variables `CLIENT_API_KEY` (a secret you generate for calling this service) and `EXA_API_KEY` (a credential obtained from Exa).
5. Start the service with Uvicorn.
6. Open `http://127.0.0.1:8000/docs` to inspect the interactive OpenAPI documentation.

Commands (macOS/Linux):

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    export CLIENT_API_KEY='replace-with-your-own-secret'
    export EXA_API_KEY='your-exa-api-key'
    uvicorn app:app --reload

Do not commit real credentials, `.env` files, or sensitive data. Production secrets should be managed by an appropriate secrets manager.

## API reference

### `GET /health`

Returns a basic health response:

    {"status": "ok"}

### `POST /search`

Authentication header: `x-client-key` matching `CLIENT_API_KEY`.

Example request body:

    {
      "query": "reliable search API integration patterns",
      "limit": 5
    }

Example response format (*illustrative; not a response from a real Exa request*):

    {
      "results": [
        {
          "title": "Example result",
          "url": "https://example.org/resource",
          "highlights": ["An illustrative excerpt for showing response structure."]
        }
      ]
    }

Input validation errors use HTTP 422, unauthorized requests use 401, and throttled requests use 429. Upstream failures are mapped to appropriate 502, 503, or 504 responses without exposing provider credentials.

## Testing

Run the local test suite:

    python -m pytest -q

Tests use mocked Exa responses and do not send external API requests. They cover:

- Health endpoint availability
- Client API key requirement
- Invalid query rejection
- Successful response normalization from a stubbed Exa response

Additional test coverage is a future improvement, including retry exhaustion, malformed upstream responses, concurrent limits, and integration testing against a live Exa account.

## Docker

Build and run a container (after installing Docker):

    docker build -t exa-search-api .
    docker run --rm -p 8000:8000 -e CLIENT_API_KEY='replace-with-your-own-secret' -e EXA_API_KEY='your-exa-api-key' exa-search-api

The container setup is intended for development/demonstration. It has not been hardened or verified for a production hosting environment.

## Engineering decisions and limitations

- **Narrow response contract:** Returns only fields needed by an integrating client instead of exposing the entire upstream response.
- **Bounded upstream requests:** Timeouts and limited retries prevent indefinitely blocked requests; production retries should add exponential backoff and jitter.
- **Basic protection at the edge:** Input validation and API-key authentication help limit malformed and unauthorized requests. A real multi-tenant application would require stronger identity and tenant-scoped authorization.
- **Local rate limits:** The in-memory rate limiter only coordinates requests visible to the same process and must be replaced with a shared store for multiple workers or replicas.
- **Observability:** The health endpoint is not a substitute for structured logs, request IDs, tracing, metrics, error budgets, and alerting.
- **Secure operations:** Productionization would also require secret rotation, sensitive-data review, automated deployments, dependency checks, and load testing.

## Future improvements

1. Validate the integration against an Exa test account with real credentials.
2. Add full test coverage for retries, timeouts, rate limiting, and malformed provider responses.
3. Add structured logging, tracing, and latency/error metrics.
4. Implement persistent rate limiting and tenant-level authentication.
5. Deploy to a managed cloud environment with TLS, secrets management, CI/CD, and monitoring.
6. Capture search quality feedback and build a small evaluation dataset for retrieval relevance.

## Documentation and attribution

- [Exa documentation](https://exa.ai/docs)
- [FastAPI documentation](https://fastapi.tiangolo.com/)

This project is an independent learning and portfolio implementation using Exa's public API; it is not an official Exa product or an Exa customer deployment.
