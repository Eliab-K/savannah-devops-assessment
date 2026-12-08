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
a)	Created Git repository for a simple web application. 
b)	I Built the application with Python (Flask) backed by a PostgreSQL database. 
c)	The Application exposes a basic REST API with a few end points. This enabled me to demonstrate a real service with real data.
d)	I then pushed the repository to GitHub for more organized tracking. 


**Evidence**

![GitHub repository with the project files and commit history](docs/screenshots/task1-github-repo.png)

![git remote -v showing the GitHub origin](docs/screenshots/task1-git-remote.png)

Challenges:

   I didn’t encounter any challenges at this point but one needs to be keen not to hardcode sensitive information such as passwords, API keys, access credentials, and other secrets in application code or configuration files. These should instead be managed securely using environment variables, GitHub Actions Secrets, and appropriate IAM permissions.

AI Use:
     I used AI to Scaffold the Flask application and also the initial database schema before designing what will fit my need and give me solutions.


## Task 2: Containerization with Docker
a)	I used Python base image to write Dockerfile for the Flask Application.
b)	The container exposes port 5000.
c)	I used Docker Compose to wire the web application and PostgreSQL together.
d)	Established Volume for database persistence.
e)	Dedicated Bridge Network for the containers to communicate effectively.

This image below confirms the web server is live and running:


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

GitHub Link to task 2: github.com/Eliab-K/savannah-devops-assessment 

Challenges:

      This one honestly ran smoothly but lets say frequent changes in my laptop IP slowing me down a minute.

AI Use:

a)	AI provided the initial Python base image to write Dockerfile for the Flask Application.


## Task 3: Cloud infrastructure
    I deployed an EC2 instance on AWS IN eu-north-1 (Stockholm) running Amazon Linux 2023.

 The instance was configured with:

a)	An elastic IP for static public address.
b)	A security group allowing SSH (Port 22) from my IP. HTTP (port 80).
c)	Configured and enabled Nginx service.


EC2 Instances as shown below:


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

Summary for Task 3:

Item	Value
Instance name	savannah-web-server
Instance type	t3.micro (2 vCPU)
Operating system	Amazon Linux 2023
Availability zone	eu-north-1b
Static IP	Elastic IP 16.192.109.188, associated with the instance
Security group	savannah-web-sg
SSH key pair	savannah-devops-key
Status checks	3/3 passed


Challenges: 

No major challenge encountered on this orchestration as its straight forward…but one needs to be extra careful to ensure the security groups don’t over-permission privileges as this will pose a serious security risk.

AI Usage: 

Minimal, just to confirm everything looks good with no errors but also to ensure best practices are applied throughout all cloud integrations.


## Task 4: Cloud storage
Cloud Storage and Networking. 
I used Amazon S3 on AWS for cloud storage.

a)	Created an S3 bucket with versioning enabled.
b)	Blocked all public access.
c)	Created a bucket policy granting read access to the EC2 instance’s IAM  role only, thereby making good use of Principle of least privilege.
d)	Uploaded a file to it using AWS CLI.
e)	Retrieve the file using a pre-signed URL to demonstrate controlled access that’s private.


S3 Bucket creation and private retrieval Successfully completed as shown below:


**Evidence**

![S3 bucket with the uploaded object](docs/screenshots/task4-s3-bucket.png)

![CLI upload, download and cat of the file from the EC2 instance](docs/screenshots/task4-cli-upload-download.png)

![Object properties in the S3 console](docs/screenshots/task4-s3-object.png)

The Task 4 files pushed to GitHub:

![Task 4 pushed to GitHub](docs/screenshots/task4-git-push.png)


Challenges:

a)	Challenge in getting the IAM role trust relationship. Modifying policies and roles took longer than expected since set up included 3rd party tools and I needed a robust secure Storage and Networking system that meets DevOps Best Practices.

AI Usage:
a)	I wrote the bucket policy and IAM role trust document myself but AI assisted with CLI Syntax for generating pre-signed URLs. 


## Task 5: Infrastructure as code
 I used AWS CloudFormation to define and deploy the Infrastructure as Code. I believe Its therefore more cost effective than Terraform as unused resources are automatically rolled back and sometimes discarded, thereby saving on long run costs.

Template Provisions:

a)	VPC with Public and Private subnets across 2 Availability Zones.
b)	An Internet Gateway and Route Table.
c)	A Security Group with the same rules as Task 3.
d)	EC2 instance referencing the security group and the subnet.
e)	Elastic IP associated with the instance.













I opted for cloud formation since it automatically rolls back unused resources meaning its better in Savings.


**Evidence**

![CloudFormation stack status and outputs](docs/screenshots/task5-stack-outputs.png)

![Instance created by the stack, running](docs/screenshots/task5-instance-running.png)

The Task 5 template pushed to GitHub:

![Task 5 pushed to GitHub](docs/screenshots/task5-git-push.png)

Challenges:
No major challenge but Access Key and Access tokens need to be handled carefully and stored in Secrets manager to ensure best practices and security of our infrastructure. Required so that I could use CLI to deploy the AWS resources using Cloud formation.




 AI Usage: 
I had to restructure the networking section, add parameters and resolve the dependencies as AI only Provided the initial template skeleton.


## Task 6: CI/CD pipeline
I set up GitHub Actions pipeline.

a)	It Runs On every Push to main.
b)	It builds the Docker Image and runs the test suite.
c)	Pushes the image to Amazon ECR.
d)	SSHs into the EC2 instance and pulls the latest image, stopping and restarting the container via Docker Compose.

Best practices:
a)	Artifact are stored on S3 with versioning enabled.
b)	Secrets (SSH keys, AWS Credentials) are stored in GitHub Action secrets- Not stored in the repository.



Secrets and variables safely stored in secrets..as shown below:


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

Challenges:

a)	No major challenge but extra caution should be taken to avoid repetitive failures due to systematic procedures set to ensure pipeline is robust, secure and reliable. This included modifications of several roles and policies to ensure everything runs well.

AI Usage:
a)	I wrote the deployment step but used AI to scp...to copy files directly, which I replaced with an ECR pull approach that’s cleaner without requiring me to copy credentials to the instance directly.


## Task 7: SRE, monitoring and alerting
I deployed Prometheus and Grafana as containers within the same Docker Compose stack, alongside cAdvisor for container-level metrics collection.

a)	Prometheus scrapes cAdvisor every 15 sec.
b)	Grafana is configured with Prometheus as its data source.
c)	I imported cAdvisor dashboard which provides CPU.memory,network and container info panels out of the box.
d)	I created custom alert rile in Grafana: Linked it to my private email, Kaykutah24@gmail.com. It alerts me when any container’s CPU usage exceeds 80% for more than 2 minutes, evaluated every 1 minute.

5 Containers looking healthy and good.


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


I set up the following Incidence Response Procedures.

a)	High CPU Alert

1.	Acknowledge the alert in Grafana to suppress repeat notifications.
2.	SSH into the EC2 instance.
3.	Identify the offending container: docker stats -no-stream.
4.	Check application logs: docker logs <container-name> --tail 100
5.	If the container is in a crash loop, restart it: docker compose restart <service>
6.	If the issue persists, scale down non-critical containers to free resources
7.	Document the incident: time, affected container, root cause, resolution, and any follow-up action required.


b)	Container Down

1)	Check container status: docker compose ps
2)	Review exit code and logs: docker logs <container-name>
3)	Restart the service: docker compose up -d <service>
4)	If the image is corrupt, re-pull: docker compose pull <service> && docker compose up -d <service>
5)	Escalate if the database container is affected — do not restart without confirming data volume integrity first


Challenges: 
a)	Prometheus configuration required matching the job name exactly to what cAdvisor exposes. A mismatch meant metrics are collected but dashboard panels show no data.
AI Usage:
a)	I decided on what to monitor and integrated what thresholds made sense, but AI helped in drafting the Prometheus scrape configs block and Grafana alert rule PromQL query.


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
