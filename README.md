# MixTape BackEnd

## Prerequisites
1. Generate self-signed SSL certs (gitignored)

```
mkdir -p certs && openssl req -x509 -newkey rsa:4096 -keyout certs/key.pem -out certs/cert.pem -days 365 -nodes -subj "/CN=localhost"
```

2. Create a `.env` file with the following:

```
SSL_KEYFILE=./certs/key.pem
SSL_CERTFILE=./certs/cert.pem
```

## Running

```
uv run --env-file=.env uvicorn main:create_app --factory --reload --ssl-keyfile=./certs/key.pem --ssl-certfile=./certs/cert.pem
```

| Argument | Reason |
|---|---|
| `--env-file=.env` | Loads environment variables (e.g. `SSL_KEYFILE`, `SSL_CERTFILE`) into the app's pydantic settings before startup |
| `main:create_app` | Points uvicorn to the factory function instead of a pre-built app instance |
| `--factory` | Tells uvicorn to call `create_app()` to construct the app, rather than treating it as an already-instantiated `FastAPI` object |
| `--reload` | Watches source files and restarts the server on changes during development |
| `--ssl-keyfile` | Passes the private key directly to uvicorn so it binds an HTTPS listener — uvicorn does not read `SSL_KEYFILE` from the environment on its own |
| `--ssl-certfile` | Passes the certificate directly to uvicorn for the same reason — required alongside `--ssl-keyfile` to complete the TLS handshake |

## Testing
```
uv run pytest
```
