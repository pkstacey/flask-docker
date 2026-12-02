# Flask Expert Finder

A Flask application that accepts a source-page URL, extracts expert names and
designations, and stores the results in a local SQLite database.

## Architecture

- `slide45_flask_validation.py` is the Flask application entry point.
- `templates/` contains the HTML pages rendered by Flask.
- `experts_table` is created in `experts.db` when the application starts.
  The database is runtime data and is intentionally excluded from Git and the
  Docker build context; each new container starts with an empty database.
- Gunicorn serves the application on port `8000`. The container runs as a
  non-root user.

The app fetches the URL submitted through its form. Only submit URLs you trust.
Do not expose this development application to untrusted users without adding
appropriate request validation and security controls.

## Dependencies

The direct third-party dependencies are Flask, Requests, Beautiful Soup 4, and
Gunicorn. Python's `sqlite3` and `urllib.parse` modules are part of the Python
standard library. Install pinned-compatible ranges from `requirements.txt`.

## Run with Python

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
gunicorn --bind 127.0.0.1:8000 slide45_flask_validation:app
```

Open <http://127.0.0.1:8000/>. This runs the application with Python; it does
not require Docker.

## Container build and run

The GitHub Actions workflow builds the image on a GitHub-hosted Ubuntu runner,
runs it there, and checks that an HTTP request to `/` succeeds before publishing
the image to GitHub Container Registry (GHCR). No Docker installation or
container execution on a developer laptop is needed.

On a cloud runner or another approved Docker host, the equivalent commands are:

```sh
docker build -t flask-expert-finder .
docker run --rm -p 8000:8000 flask-expert-finder
```

Then open <http://127.0.0.1:8000/> from that host or its permitted network.
The application writes its SQLite database inside the container. Data is
ephemeral unless a persistent volume is configured.

## Continuous integration and image publishing

Pushing to `main` runs `.github/workflows/container.yml` on GitHub Actions.
The workflow builds the image, starts the container on the hosted runner, and
checks the landing page over HTTP. Only after that check passes does it push
the image to `ghcr.io/<owner>/<repository>` with commit and `latest` tags.

The workflow uses the repository-provided `GITHUB_TOKEN`; no registry
credentials should be committed. The OCI source label links the GHCR package
to the repository before its first publication. GHCR creates new packages as
private by default and automatically inherits access permissions from a linked
repository unless that behavior has been disabled for the account. Verify the
package settings after the first successful workflow run.

## Compose

Docker Compose is not needed: this application is a single service with no
external service dependency.
