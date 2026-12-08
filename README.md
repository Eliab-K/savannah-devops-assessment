# DevOps Engineer Take-Home Assessment: Savannah Informatics

**Candidate:** Eliab Kisienya Kuta
**Repository:** https://github.com/Eliab-K/savannah-devops-assessment
**Region used:** AWS `eu-north-1` (Stockholm)

Overview:
   Thank you for the opportunity to undertake this assessment. I approached it as a practical opportunity to demonstrate my skills in cloud infrastructure, automation, CI/CD, and DevOps practices while solving real-world technical challenges.
    I also used the exercise to learn, explore new tools, and strengthen my understanding of modern infrastructure management. I look forward to walking you through my implementation and the decisions I made along the way.

This repo holds my submission. Each task below says what I built, how it can be checked, the problems I hit, where I used AI, and the gaps I know about. Screenshots are in `docs/screenshots/`.

| Task | Topic | Status |
|------|-------|--------|
| 1 | Version control integration | Complete |
| 2 | Containerization with Docker | Complete |
| 3 | Cloud infrastructure (VM) | Complete |
| 4 | Cloud storage | Complete, with a known permissions gap |
| 5 | Infrastructure as code | Complete, with known gaps |
| 6 | CI/CD pipeline | Complete, with a known design weakness |
| 7 | SRE: monitoring and alerting | Complete, notification routing still to verify |
| Bonus | KVM / hypervisor | Not attempted |

**Total time spent:** 8 hours


## Task 1: Version control integration
**Built:** A Flask notes API backed by PostgreSQL. Endpoints: `/` (info), `/health` (liveness, no database), `/ready` (checks the database, 503 if down), `/metrics` (Prometheus), `/notes` (list and create) and `/notes/<id>` (read and delete). One table, `notes`, defined in `database/schema.sql`.

**Repository and security:**
- The database URL comes from the `DATABASE_URL` environment variable, built from a git-ignored `.env`. Only `.env.example` with a dummy password is committed. I checked this with `git check-ignore -v .env`.
- `.gitignore` also excludes `*.pem` and Terraform state.
- All SQL is parameterised, and `POST /notes` rejects a missing or oversized title with 400.
- Pushes go over HTTPS using the GitHub CLI credential helper.
- The history is made of small commits (conventional-commit style). The ignore rules went in first, so nothing sensitive could enter later.

**Evidence**

![GitHub repository with the project files and commit history](docs/screenshots/task1-github-repo.png)

![git remote -v showing the GitHub origin](docs/screenshots/task1-git-remote.png)

**Challenges:** My project folder already had empty directories from an earlier setup, so I ran `git log` to confirm there were no commits or remote before building in it.

**AI use:** Claude scaffolded the Flask app and schema. I read and ran the code, and I wrote the commit messages and chose the commit order.

## Task 2: Containerization with Docker
**Built:**
- A multi-stage `Dockerfile`: dependencies are installed in a builder stage, and the final `python:3.12-slim` image carries only the packages and `app/`, runs as a non-root user (UID 10001), declares `EXPOSE 8000`, and has a `HEALTHCHECK` on `/health`. It runs under Gunicorn with one worker and four threads, so the in-process Prometheus counters stay correct.
- A `docker-compose.yml` with two services. `db` is `postgres:16-alpine` with a named volume, a `pg_isready` healthcheck, and the schema mounted into the init folder. `web` builds the Dockerfile, publishes port 8000, and waits for the database to be healthy. The database has no published port, so it is reachable only on the Compose network.
- Compose refuses to start if `POSTGRES_PASSWORD` is empty.

**Check it:**
```bash
cp .env.example .env     # set POSTGRES_PASSWORD
docker compose up -d --build
curl localhost:8000/health
```
Both containers report `healthy`, and a note created through the API is stored in Postgres and read back.

**Evidence**

![docker-compose.yml](docs/screenshots/task2-compose-file.png)

![docker compose ps: both containers healthy](docs/screenshots/task2-compose-ps.png)

![Container logs showing Gunicorn and the health checks returning 200](docs/screenshots/task2-compose-logs.png)

The app answering on `localhost:8000` (run on my Mac):

![App response on localhost:8000](docs/screenshots/task2-localhost-response.png)

**Challenges:** The first build failed with `DeadlineExceeded` while loading metadata for `python:3.12-slim` from Docker Hub. I pulled the image separately and rebuilt. The `pip install` layer took about 255 seconds on my connection, and later builds reuse the cache.

**AI use:** Claude drafted the Dockerfile and Compose file. I ran the stack and verified the results. The one-worker choice and the separate liveness and readiness checks are decisions I can explain.

**Known limitation:** `schema.sql` only runs on an empty volume. A real schema change would need a migration tool.

## Task 3: Cloud infrastructure
**Built:** One EC2 instance, `savannah-web-server` (`t3.micro`, Amazon Linux 2023, `eu-north-1b`), created in the console.
- **Static IP:** Elastic IP `16.192.109.188`, associated with the instance.
- **SSH:** key pair `savannah-devops-key`, login as `ec2-user`.
- **Security group `savannah-web-sg`:** port 22 from my admin IP only (a `/32`) and port 80 from anywhere. Outbound is the default allow-all.
- **User data:** a bash script run by cloud-init on first boot updates packages, installs Nginx, writes a custom landing page and enables Nginx at boot. I confirmed what ran by reading `/var/lib/cloud/instance/user-data.txt` on the server. The script is in `task3/user-data.sh`.
- IMDSv2 is required on the instance.

**Check it:** `http://16.192.109.188` serves the landing page, and `curl -I` returns `200 OK` from Nginx.

**Evidence**

The instance, running with 3/3 status checks:

![EC2 instance running](docs/screenshots/task3-instance-running.png)

The Elastic IP associated with the instance (the second, unassociated address in this view was released afterwards to avoid idle charges):

![Elastic IP addresses](docs/screenshots/task3-elastic-ip.png)

Security group rules (SSH from my IP only, HTTP from anywhere, default outbound):

![Security group inbound and outbound rules](docs/screenshots/task3-security-group-rules.png)

The security groups in the account (the default one and `savannah-web-sg`):

![Security groups list](docs/screenshots/task3-security-groups-list.png)

The landing page served by Nginx. The `Â·` is the encoding glitch described below:

![Custom landing page served from the Elastic IP](docs/screenshots/task3-landing-page.png)

Checking the host firewall: `firewalld` is not installed on the instance (see the known gap below):

![firewall-cmd not found on the instance](docs/screenshots/task3-firewalld-check.png)

The Task 3 files pushed to GitHub:

![Task 3 pushed to GitHub](docs/screenshots/task3-git-push.png)

**Challenges:**
- My public IP changed during the work (mobile and shared networks), so SSH timed out because the security group only allows my old address. I fixed it by updating the SSH rule to my new IP. This is the cost of locking SSH to one address.
- The first version of the landing page showed `Â·` where I typed a middle dot, because the HTML had no charset declaration.

**AI use:** Claude helped me check the deployment against the task criteria and diagnose the encoding problem. I created the instance, security group and Elastic IP myself and ran every check on the server.

**Known gap:** The only firewall is the AWS security group. `firewalld` is not installed on the instance.

## Task 4: Cloud storage
**Built:** An S3 bucket, `savannah-devops-task4`, in `eu-north-1`. I created it with the AWS CLI from the EC2 instance, using an IAM role (`savannah-ec2-s3-role`) attached to the instance, so no access keys are stored on the server. I uploaded `task4-sample.txt` with `aws s3 cp`, then downloaded it back and checked its contents with `cat`.

**Check it:** The commands and output are in `task4/README.md` and in the screenshots.

**Evidence**

![S3 bucket with the uploaded object](docs/screenshots/task4-s3-bucket.png)

![CLI upload, download and cat of the file from the EC2 instance](docs/screenshots/task4-cli-upload-download.png)

![Object properties in the S3 console](docs/screenshots/task4-s3-object.png)

The Task 4 files pushed to GitHub:

![Task 4 pushed to GitHub](docs/screenshots/task4-git-push.png)

**Challenges:** The instance had no credentials at first (`Unable to locate credentials`). I created the role and attached it to the instance rather than putting access keys on it.

**AI use:** Claude supplied the CLI syntax and suggested the instance-role approach.

**Known gap:** The role has `AmazonS3FullAccess`, which is much broader than needed. A least-privilege policy would allow only get, put and list on this one bucket.

## Task 5: Infrastructure as code
**Built:** A CloudFormation template, `task5/infrastructure.yaml`, deployed as stack `savannah-task5-stack`. It defines a VPC (`10.0.0.0/16`), an internet gateway and its attachment, one public subnet, a route table with a default route and its association, a security group, and a `t3.micro` Amazon Linux 2023 instance. Outputs list the VPC, subnet, security group and instance IDs.

**Dependencies:** Most are implicit through `!Ref` (the subnet needs the VPC, the instance needs the subnet and security group). The route has an explicit `DependsOn: AttachGateway`, because the gateway must be attached before the route can be created.

**Check it:** The stack reached `CREATE_COMPLETE` and the instance is running.

**Evidence**

![CloudFormation stack status and outputs](docs/screenshots/task5-stack-outputs.png)

![Instance created by the stack, running](docs/screenshots/task5-instance-running.png)

The Task 5 template pushed to GitHub:

![Task 5 pushed to GitHub](docs/screenshots/task5-git-push.png)

**Challenges:** The first deployment rolled back with `ROLLBACK_IN_PROGRESS`. The stack events showed the AMI ID did not exist in `eu-north-1`, so I replaced it with the correct ID and redeployed. I also hit `AccessDenied` running it from the EC2 instance (its role only has S3 permissions) and expired local credentials, and ran it from my machine instead.

**Why CloudFormation:** I chose it over Terraform because it is native to AWS and keeps no local state file to protect.

**AI use:** Claude and the AWS console assistant provided the template skeleton. I diagnosed the rollback from the stack events.

**Known gaps:**
- The template has one public subnet only (no private subnet).
- The security group allows SSH from `0.0.0.0/0`. A parameter for my admin IP would fix this, and it is the first thing I would change.
- The AMI ID is hard-coded. An SSM parameter lookup would stay current.

## Task 6: CI/CD pipeline
**Built:** I first installed Docker and Compose on the Task 3 instance (its user data only installed Nginx). Then a GitHub Actions workflow, `.github/workflows/deploy.yml`, that runs on every push to `main`:
1. Checks out the code.
2. Configures AWS credentials from GitHub Secrets.
3. Zips the project and uploads it to S3 (`s3://savannah-devops-task4/artifacts/app.zip`).
4. Connects to the Task 3 instance over SSH, pulls the latest code, writes the database password from a secret into `.env`, and runs `docker compose down` and `docker compose up -d --build`.

Secrets (AWS keys, SSH key, host, user) are stored as GitHub Actions secrets, not in the repository. After the pipeline ran, the app answered on the instance and `docker compose ps` showed both containers healthy.

**Evidence**

Secrets are stored as GitHub Actions secrets (names only are visible):

![GitHub Actions secrets](docs/screenshots/task6-github-secrets.png)

The workflow file:

![deploy.yml](docs/screenshots/task6-deploy-workflow.png)

A successful run (#7):

![Successful pipeline run](docs/screenshots/task6-pipeline-success.png)

Docker on the instance, and the stack started by the pipeline:

![Docker running on the EC2 instance](docs/screenshots/task6-docker-on-instance.png)

![docker compose up result](docs/screenshots/task6-compose-up.png)

![docker compose ps on the instance](docs/screenshots/task6-compose-ps.png)

Same check, larger view:

![docker compose ps on the instance, larger view](docs/screenshots/task6-compose-ps-large.png)

The deployed app answering on the instance (this needed port 8000 opened in the security group):

![App response from the Elastic IP on port 8000](docs/screenshots/task6-app-response.png)

**Challenges:** It took several runs. In order: a wrong S3 bucket name (`NoSuchBucket`), a missing S3 permission on the deploy user (`AccessDenied`), an SSH timeout because port 22 only allowed my IP, an SSH authentication failure from a badly pasted key, and a mistyped secret (signature mismatch). On the instance, Compose reported that it needs buildx 0.17.0 or later, and there was an `.env` problem; I fixed both and retriggered the pipeline, which is the successful run #7. I read the failing step in each run and fixed it.

**AI use:** Claude and the AWS console assistant drafted the workflow and suggested fixes. I applied each fix and read the logs.

**Known gaps (I would change these first):**
- The pipeline authenticates with long-lived IAM access keys. GitHub's OIDC with a role limited to this repository's `main` branch would remove stored keys.
- SSH from GitHub's runners needs port 22 reachable from outside my own IP. Deploying through AWS SSM Run Command would need no inbound port.
- The S3 artifact is uploaded but the deploy uses `git pull`, so the artifact is not what actually gets deployed.
- The workflow does not build a separate image, run tests, or push to a registry.

## Task 7: SRE, monitoring and alerting
**Built:** Prometheus, Grafana and cAdvisor added to the same Compose stack. Prometheus scrapes cAdvisor every 15 seconds, Grafana uses Prometheus as its data source, and I imported the cAdvisor dashboard (ID 14282), which shows CPU, memory and network for all five containers.

**Alert:** A Grafana rule, "High Container CPU", with the query `sum(rate(container_cpu_usage_seconds_total{job="cadvisor"}[2m])) by (name) * 100`. It fires when a container is above 80%, evaluated every minute with a 2-minute pending period. I chose CPU first because a CPU-bound container is the earliest visible sign of trouble on a small instance.

**Evidence**

![All five containers up on the instance](docs/screenshots/task7-compose-ps.png)

The stack starting, with the monitoring images pulled and built:

![docker compose up with Prometheus, Grafana and cAdvisor](docs/screenshots/task7-compose-up.png)

![Prometheus targets: cAdvisor and Prometheus both UP](docs/screenshots/task7-prometheus-targets.png)

![Grafana reachable on port 3000](docs/screenshots/task7-grafana-login.png)

![Grafana data source pointing at Prometheus](docs/screenshots/task7-grafana-datasource.png)

The data source test:

![Grafana: successfully queried the Prometheus API](docs/screenshots/task7-prometheus-query-ok.png)

Importing the cAdvisor dashboard:

![Importing dashboard 14282](docs/screenshots/task7-dashboard-import.png)

![cAdvisor dashboard with live CPU and memory for all containers](docs/screenshots/task7-cadvisor-dashboard.png)

The container list panel:

![Containers info panel](docs/screenshots/task7-containers-info.png)

![Alert rule query and 80% condition](docs/screenshots/task7-alert-rule.png)

![Alert rule preview: all containers normal](docs/screenshots/task7-alert-preview.png)

![Email contact point (not yet attached to the notification policy)](docs/screenshots/task7-contact-point.png)

**Challenges:** The scrape job name has to match what Prometheus expects, or the dashboard panels show no data.

**AI use:** I decided what to monitor and the thresholds. Claude helped draft the scrape configuration and the PromQL query.

**Known gaps:**
- I created an email contact point, but the default notification policy has no integration, so I still need to route alerts to the contact point and send a test notification.
- Grafana (3000) and Prometheus (9090) are exposed to the internet. Prometheus has no authentication, so both should be limited to my IP or placed behind a proxy.
- There are alerts for CPU only. A container-down alert and an HTTP availability check on `/health` would be the next two.

### Incident response procedures
**High CPU alert**
1. Acknowledge the alert in Grafana to stop repeat notifications.
2. SSH into the instance.
3. Find the busy container: `docker stats --no-stream`.
4. Read its recent logs: `docker logs <container> --tail 100`.
5. If it is crash-looping, restart it: `docker compose restart <service>`.
6. If the problem persists, stop non-critical containers (cAdvisor, Grafana) to free resources.
7. Record the incident: time, affected container, root cause, resolution and follow-up.

**Container down**
1. Check status: `docker compose ps`.
2. Review the exit code and logs: `docker logs <container>`.
3. Restart it: `docker compose up -d <service>`.
4. If the image looks corrupt, re-pull: `docker compose pull <service> && docker compose up -d <service>`.
5. If the database container is affected, do not restart it until I have checked the data volume is intact.

---

# AI reflection
1. **What I used AI for, per task.** Task 1: scaffolding the Flask app and schema. Task 2: Dockerfile and Compose drafting. Task 3: checking the deployment against the criteria and diagnosing the encoding bug. Task 4: CLI syntax and the instance-role approach. Task 5: the CloudFormation skeleton. Task 6: the workflow YAML and error fixes. Task 7: scrape configuration and the alert query.
2. **Tools.** Claude in chat and the Amazon Q assistant in the AWS console. I used no spec-driven framework. I worked one task at a time, tested each one before moving on, and committed per task.
3. **An AI suggestion that improved my work.** I asked Claude to build the app and containers so that health and readiness were separate and the container ran as a non-root user with a healthcheck. That gave me a structure I could reuse for the monitoring task, since `/metrics` was already there.
4. **AI output that was wrong or unsafe.** Three examples I caught: a CloudFormation template with an AMI ID that does not exist in `eu-north-1` (the stack rolled back and the events told me why); a pipeline with the wrong S3 bucket name (`NoSuchBucket` in the run log); and advice to open SSH to `0.0.0.0/0` and to attach `AmazonS3FullAccess` and `IAMFullAccess` to make errors go away. Those last two work but are over-broad, and I list them under known gaps instead of treating them as done.
5. **Two decisions without AI.** I chose `eu-north-1` as the region. I chose CloudFormation over Terraform, against the advice of one assistant, because it is native to AWS and keeps no state file.
6. **What I would struggle to defend.** The deploy pipeline: it uses long-lived access keys and needs SSH reachable from outside my own IP, and the S3 artifact is not what gets deployed. I know the fix (OIDC and SSM Run Command), but I did not implement it.

*I used Claude to tidy the wording of this README. The work, commands and results described are mine.*
