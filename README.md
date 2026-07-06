# Prompt Manager

Prompt Manager is a React frontend backed by four FastAPI services. The
container setup runs the complete application, persistent storage, and an ngrok
tunnel on one private Docker network.

## Architecture and ports

```text
Browser / ngrok
       |
       v
frontend (Nginx + React :5173)
  |       |          |
  v       v          v
prompt   review     file
:8000    :8001      :8003
  |         |
  v         +------> prompt-service
llm :8002
  |
  v
OpenRouter
```

| Port | Container | Reason |
| --- | --- | --- |
| `8000` | prompt-service | Owns prompt/chat APIs and the SQLite database. |
| `8001` | review-service | Owns review APIs and JSON review records. |
| `8002` | llm-service | Isolates stateless OpenRouter calls. |
| `8003` | file-service | Owns document upload, extraction, and storage. |
| `5173` | frontend | Serves the production React build and proxies browser API requests. |
| `4040` | ngrok inspector | Shows active tunnels and the generated public URL. |

All containers join `prompt-network`. Compose DNS therefore resolves service
names such as `http://llm-service:8002`; no container uses host loopback to
reach another service. A single network is sufficient because these services
form one application, keeps configuration simple, and leaves inter-service
ports private to that network even though the development Compose file also
publishes the APIs for debugging.

The browser itself cannot resolve Docker DNS names. The frontend Nginx server
solves that boundary: React uses same-origin `/api/...` URLs, then Nginx proxies
prompts/chats to `prompt-service`, reviews to `review-service`, and documents to
`file-service`.

## Configuration

Each application has exactly one local configuration file:

| File | Read by |
| --- | --- |
| `prompt-service/.env` | prompt-service (`python-dotenv` locally, Compose `env_file` in Docker) |
| `review-service/.env` | review-service |
| `llm-service/.env` | llm-service; this is where `OPENROUTER_API_KEY` belongs |
| `file-service/.env` | file-service |
| `frontend/.env` | Vite local development only |
| `docker/.env` | Compose interpolation only (ngrok token and image/tag settings) |

Create them from the committed examples:

```powershell
Copy-Item prompt-service/.env.example prompt-service/.env
Copy-Item review-service/.env.example review-service/.env
Copy-Item llm-service/.env.example llm-service/.env
Copy-Item file-service/.env.example file-service/.env
Copy-Item frontend/.env.example frontend/.env
Copy-Item docker/.env.example docker/.env
```

Set `OPENROUTER_API_KEY` in `llm-service/.env` and `NGROK_AUTHTOKEN` in
`docker/.env`. Do not commit these files.

The Compose `env_file` entries are optional so a fresh checkout can start with
safe defaults, but an OpenRouter key is required for LLM generation and an
ngrok auth token is required for a public tunnel. Compose deliberately
overrides storage paths and inter-service URLs with container-safe values.
Named volumes persist:

- `prompt_data`: SQLite prompt/chat database
- `review_data`: review JSON files
- `file_data`: uploaded files, extracted text, and metadata

The frontend is compiled into static files. Its Docker build forces API base
URLs to empty strings so it uses the Nginx same-origin proxy; `frontend/.env`
remains useful only when running `npm run dev` outside Docker.

## Run everything

From the repository root:

```powershell
docker compose --env-file docker/.env -f docker/docker-compose.yml up -d --build
docker compose --env-file docker/.env -f docker/docker-compose.yml ps
```

Open `http://localhost:5173`. The individual API documentation pages are also
available at `http://localhost:8000/docs`, `:8001/docs`, `:8002/docs`, and
`:8003/docs`.

Services have health checks, dependency ordering, and `restart:
unless-stopped`, so `up -d` brings them back automatically. To inspect failures:

```powershell
docker compose --env-file docker/.env -f docker/docker-compose.yml logs --tail 100
```

Stop containers without deleting data:

```powershell
docker compose --env-file docker/.env -f docker/docker-compose.yml down
```

Add `--volumes` only when intentionally deleting all persisted application
data.

## ngrok public URL

The `ngrok` container waits for the frontend health check and then tunnels to
`frontend:5173` over `prompt-network`. After startup, retrieve its HTTPS URL:

```powershell
(Invoke-RestMethod http://localhost:4040/api/tunnels).tunnels.public_url
```

That URL is shareable, and API requests work through it because they remain on
the same origin and are proxied by Nginx.

ngrok requires an account auth token. If the container cannot establish a
tunnel (for example, an older Compose version does not support optional
`env_file` syntax, or a corporate network blocks the container), start the five
application containers and run ngrok on the host instead:

```powershell
ngrok config add-authtoken YOUR_TOKEN
ngrok http 5173
```

For old Compose releases, create every service `.env` from its example or
upgrade to Docker Compose 2.24+.

## CI/CD and image versions

[`.github/workflows/docker-publish.yml`](.github/workflows/docker-publish.yml)
runs on every repository push and can also be started manually. It:

1. compiles all Python sources and performs a clean frontend build;
2. builds all five images with BuildKit;
3. stops the workflow if any verification or build fails;
4. pushes only after all five images build successfully;
5. uses the built-in `GITHUB_TOKEN` for GitHub Container Registry.

Each image receives:

- `v<github.run_number>` — monotonically increasing workflow version, such as
  `v42`;
- `sha-<full-commit-sha>` — immutable source traceability;
- `latest` — the newest successful `main` build.

Images are published as:

```text
ghcr.io/zarrarabbasi450-alt/prompt-service:v<run-number>
ghcr.io/zarrarabbasi450-alt/review-service:v<run-number>
ghcr.io/zarrarabbasi450-alt/llm-service:v<run-number>
ghcr.io/zarrarabbasi450-alt/file-service:v<run-number>
ghcr.io/zarrarabbasi450-alt/frontend:v<run-number>
```

Repository Actions must have package write permission (the workflow declares
it). To deploy published images without rebuilding, set these values in
`docker/.env`:

```dotenv
DOCKER_IMAGE_PREFIX=ghcr.io/zarrarabbasi450-alt
IMAGE_TAG=v42
```

Then run:

```powershell
docker compose --env-file docker/.env -f docker/docker-compose.yml pull
docker compose --env-file docker/.env -f docker/docker-compose.yml up -d --no-build
```

After the first successful workflow run, the packages appear at:

- `https://github.com/users/zarrarabbasi450-alt/packages/container/package/prompt-service`
- `https://github.com/users/zarrarabbasi450-alt/packages/container/package/review-service`
- `https://github.com/users/zarrarabbasi450-alt/packages/container/package/llm-service`
- `https://github.com/users/zarrarabbasi450-alt/packages/container/package/file-service`
- `https://github.com/users/zarrarabbasi450-alt/packages/container/package/frontend`

GHCR packages may initially be private. Open each package's **Package
settings**, then either grant the team lead read access or choose **Change
visibility → Public**. Private packages show a 404 page to users without
permission.

## Local verification

```powershell
python -m compileall -q prompt-service review-service llm-service file-service
Push-Location frontend
npm ci
npm run build
Pop-Location
docker compose --env-file docker/.env.example -f docker/docker-compose.yml config
```
