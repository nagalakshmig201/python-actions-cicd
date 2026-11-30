# Python Actions CI/CD and DevOps Monitoring

A FastAPI service and local DevOps portfolio stack: GitHub Actions CI and
container publishing, Gerrit code review, and Prometheus/Grafana monitoring.

## Run and test the app locally

Prerequisites: Python 3.12+ and Docker Desktop.

From PowerShell in this project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pytest
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/health` and confirm the response is
`{"status":"ok"}`. Prometheus metrics are available at
`http://127.0.0.1:8000/metrics`. Use `Ctrl+C` to stop the server.

## Build and run the app container

```powershell
docker build -t python-actions-cicd:local .
docker run --rm -p 8000:8000 python-actions-cicd:local
```

In another terminal, open `http://127.0.0.1:8000/health`. Stop the container
with `Ctrl+C`.

## GitHub Actions CI and GHCR publishing

The workflow in `.github/workflows/ci.yml` runs tests on pull requests, pushes
to `main`, and manual runs. On a push to `main`, it also builds the Docker image
and publishes `latest`, `main`, and commit-SHA tags to GitHub Container Registry
(GHCR). It uses the repository-provided `GITHUB_TOKEN`; no personal access
token or repository secret is needed. The workflow grants package-write
permission only to the publish job.

After pushing this repository to GitHub, open its **Actions** tab to follow the
test and publish jobs. The published image will be at
`ghcr.io/<owner>/python-actions-cicd`; package visibility can be changed in the
package settings if you want to share it publicly.

## Run the full local DevOps stack

Prerequisites: Docker Desktop with Docker Compose. From PowerShell in this
project folder:

```powershell
docker compose up --build -d
docker compose ps
```

| Service | URL / port | Purpose |
| --- | --- | --- |
| FastAPI app | http://localhost:8000 | Demo service |
| Gerrit | http://localhost:8080 and SSH port 29418 | Git code review |
| Prometheus | http://localhost:9090 | Scrapes app and Prometheus metrics |
| Grafana | http://localhost:3000 | Provisioned app dashboard |

Grafana's local demo login is `admin` / `admin`; change the password when
prompted. Open **Dashboards > DevOps > Python Actions CI/CD - App Overview**.
Prometheus scrapes the app's `/metrics` endpoint every 15 seconds. Generate
traffic by opening `/health` or `/version`, then allow a minute for graphs to
populate.

### Try a Gerrit code review

Gerrit is a separate local review server; it does not replace this repository's
GitHub Actions workflow. On first startup, wait for Gerrit to finish
initialization, open its web UI, and follow the setup screen to create a
project. Add your SSH public key in your Gerrit user settings. Then, in a
PowerShell terminal, clone your Gerrit project and submit a review change:

```powershell
git clone ssh://<username>@localhost:29418/<project>
Set-Location <project>
git config user.name "Your Name"
git config user.email "you@example.com"
git commit --allow-empty -m "Add first Gerrit review"
git push origin HEAD:refs/for/master
```

Use the target branch configured for your Gerrit project if it is not `master`.
The change should appear in Gerrit for review rather than being directly
merged. Gerrit, Prometheus, and Grafana data are kept in Docker named volumes.
Stop the services with `docker compose down`; to also erase their persisted
data, explicitly run `docker compose down --volumes`.

All published ports bind to localhost for local practice. Do not expose this
demo stack to an untrusted network without configuring authentication,
credentials, and TLS.
