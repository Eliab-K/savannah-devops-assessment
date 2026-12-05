README
DevOps Engineer Take-Home Assessment: Savannah Informatics

My Name: Eliab K.Kuta
Repository: https://github.com/Eliab-K/savannah-devops-assessment

This repo is my submission for the Savannah Informatics DevOps assessment. Each task below has its own write-up: what I built, how I checked it works, what went wrong along the way, and where I used AI.

My Task Progress:

TASK 1 and TASK 2:

 1 ) Version control integration Successfully completed.
 2 ) Containerization with Docker Successfully completed

 Task 3,4,5,6,7 Pending:
 
 3 ) Cloud infrastructure (VM) In progress. 
 4 ) Cloud storage Not started. 
 5 ) Infrastructure as code Not started.
 6 ) CI/CD pipeline Not started.
 7 ) SRE: monitoring and alerting Not started. 
 8 ) Bonus KVM / hypervisor Not started.

Task 1: Version control integration

What the task asked for
A Git repository for a sample project with a simple web app and a relational database, clear commit messages, and a push to a remote Git server.

What I did
I built a small notes service in Flask with PostgreSQL behind it. It is deliberately simple, because I wanted an app I can fully explain and one that gives me something real to deploy, monitor and ship through a pipeline in the later tasks.

The app exposes these endpoints:

- `GET /health` tells you the process is alive. It never touches the database.
- `GET /ready` checks that the database is reachable and returns 503 if it isn't.
- `GET /metrics` serves Prometheus metrics (request count and latency). I added this now so Task 7 doesn't need app changes.
- `GET` and `POST /notes` list and create notes. `GET` and `DELETE /notes/<id>` read and remove one.

The database has a single `notes` table (`id`, `title`, `body`, `created_at`), defined in `database/schema.sql`.

Layout of the repo so far:

app/main.py            the Flask application
database/schema.sql    the table definition
requirements.txt       pinned Python dependencies
.env.example           config template with a placeholder password
.gitignore
```
(The Dockerfile, `docker-compose.yml` and `.dockerignore` belong to Task 2.)

## How I kept it secure
- No secrets in code. The app reads its database connection string from the `DATABASE_URL` environment variable, and locally that comes from a `.env` file.
- `.env` is git-ignored. I checked this two ways: `git check-ignore -v .env` pointed at line 1 of `.gitignore`, and `git status` never listed the file. Only `.env.example`, with a dummy password, is committed.
- `.gitignore` also covers `*.pem`, `*.tfstate*` and `.terraform/`, so keys and Terraform state can't slip into the repo in the later tasks.
- Every SQL statement is parameterised, so user input is never pasted into a query.
- `POST /notes` validates input and returns 400 for a missing or oversized title.
- I push over HTTPS using the GitHub CLI credential helper, so no token sits in the repo or its config.

## Commit history
I made five commits, each one a single logical change. The ignore rules went in first, so nothing sensitive could ever enter the history afterwards.

```
22090d7 chore: add gitignore and env template
eb19f18 feat: add Flask notes API with health and metrics endpoints
bf5ab89 feat: add notes table schema
3c79eec build: add multi-stage non-root Dockerfile with healthcheck
cf3ccf9 build: add compose stack with Postgres and service healthchecks
```

## Remote
Pushed to GitHub at the link above. I made the repo public so reviewers can open it without asking for access. I checked it in the browser: all five commits show up and there is no `.env` in the tree.

## Challenges
My project folder already had empty directories in it from when I first set things up, so before building the repo I ran `git log` to confirm there were no commits and no remote hiding in there. There weren't, so I kept the folder and fitted my files to its structure (my schema went into `database/` rather than a `db/` folder, and I updated the Compose mount path to match).

## AI usage (Task 1)
I used Claude to scaffold the Flask app and schema. I read through the generated code, ran it, and made sure I understood every endpoint and query before committing. I wrote the commit messages and decided the commit order myself. I did not give any AI tool credentials.

## Time spent (Task 1)
Time: ___ hours

## Conclusion
The repo is set up cleanly, secrets are kept out of version control, the history is readable, and the code is on a public remote that anyone reviewing can open.

---

# Task 2: Containerization with Docker

## What the task asked for
Containerize the Task 1 app so the container exposes the right port, includes all its dependencies, and runs the web application.

## What I did
I wrote a Dockerfile and a Compose file that run the app and its database together.

**Dockerfile (multi-stage)**
1. A builder stage installs the pinned dependencies into an isolated folder.
2. The final stage starts from a clean `python:3.12-slim`, copies in only the installed packages and the `app/` directory, and runs as a non-root user (`appuser`, UID 10001).
3. `EXPOSE 8000` documents the port, and a `HEALTHCHECK` calls `/health`. I used Python for the probe because the slim image has no `curl`.
4. The app runs under Gunicorn with one worker and four threads.

**docker-compose.yml**
- `db` runs `postgres:16-alpine` with a named volume so data survives restarts. It has a `pg_isready` healthcheck, and `schema.sql` is mounted into the image's init folder so the table is created on first start.
- `web` builds the Dockerfile and publishes port 8000. It waits for the database to be healthy before starting.

## How to run it
```bash
git clone https://github.com/Eliab-K/savannah-devops-assessment.git
cd savannah-devops-assessment
cp .env.example .env        # then set POSTGRES_PASSWORD to a real value
docker compose up -d --build
curl localhost:8000/health
```
Compose refuses to start if `POSTGRES_PASSWORD` is empty, so the stack can't run with a blank password by accident. `docker compose down` stops it, and adding `-v` also deletes the database volume.

Proof it works
These are the real results from my machine:

```
$ curl -s localhost:8000/health
{"status":"ok"}

$ curl -s -X POST localhost:8000/notes -H 'Content-Type: application/json' -d '{"title":"first","body":"hello"}'
{"body":"hello","created_at":"Sat, 05 Dec 2026 14:51:23 GMT","id":1,"title":"first"}

$ curl -s localhost:8000/notes
[{"body":"hello","created_at":"Sat, 05 Dec 2026 14:51:23 GMT","id":1,"title":"first"}]

$ docker compose ps
savannah-devops-assessment-db-1    postgres:16-alpine   Up (healthy)   5432/tcp
savannah-devops-assessment-web-1   ...-web              Up (healthy)   0.0.0.0:8000->8000/tcp
```
A note written through the API was saved in Postgres and read back, so the app, the container and the database all work together. Both containers report healthy.

Why I built it this way
- Multi-stage build and non-root user. The final image carries no build tools, and if the app were ever compromised the attacker would not be root inside the container.
- Database port not published.The `db` service has no `ports:` entry, so Postgres is only reachable from inside the Compose network. `docker compose ps` shows `5432/tcp` with no host mapping.
- One Gunicorn worker. The Prometheus counters live in the process's memory. With several workers, each scrape of `/metrics` would show only one worker's numbers. One worker with threads keeps the metrics correct. For more capacity I would use Prometheus multiprocess mode or run more containers.
- Separate `/health` and `/ready`.Liveness shouldn't fail just because the database is down, otherwise an orchestrator would restart a perfectly healthy app. Readiness is the one that checks the database.
- Pinned versions for the dependencies and base images, so builds are repeatable.
- A limitation I know about. `schema.sql` only runs when the database volume is empty. A real schema change would need a migration tool, or `docker compose down -v` in development.

Challenges
- The first `docker compose up --build` failed with `DeadlineExceeded` while loading metadata for `python:3.12-slim` from Docker Hub, even though the Postgres image had pulled fine. I pulled the image on its own with `docker pull python:3.12-slim`, which worked, and then the rebuild ran against the local copy.
- The `pip install` step then took about 255 seconds on my connection. The Dockerfile installs dependencies in their own layer before copying the app code, so later builds reuse that cache and are much faster.

AI usage (Task 2)
I used Claude to draft the Dockerfile and Compose file. I reviewed them, ran the full stack, and verified the results above myself. I can explain each instruction and what breaks if it is removed. For example, without the `service_healthy` condition the app can start before Postgres accepts connections. The database password was generated locally with `openssl rand` and exists only in my git-ignored `.env`.

Time spent (Task 2)
Time: 2 hours (including the image pull and build delays)

Conclusion
The application builds into a small non-root image, runs next to Postgres with one command, exposes port 8000, and has been tested end to end.

Documentation note
I used Claude to tidy the wording of this README. The work, the commands and the results described in it are mine, and I checked the technical details against what I actually ran.
