# DevOps Engineer Take-Home Assessment: Savannah Informatics.

**Candidate:** Eliab Kisienya Kuta

**Repository:** https://github.com/Eliab-K/savannah-devops-assessment

**Region used:** AWS eu-north-1 (Stockholm).

Overview:

   Thank you for the opportunity to undertake this assessment. I approached it as a practical opportunity to demonstrate my skills in cloud infrastructure, automation, CI/CD, and DevOps practices while solving real-world technical challenges.
    I also used the exercise to learn, explore new tools, and strengthen my understanding of modern infrastructure management. I look forward to walking you through my implementation and the decisions I made along the way.

This repo holds my submission. Each task below says what I built, how it can be checked, the problems I hit, where I used AI, and the gaps I know about.


| Task | Topic | Status |
|------|-------|--------|
| 1 | Version control integration | Complete |
| 2 | Containerization with Docker | Complete |
| 3 | Cloud infrastructure (VM) | Complete |
| 4 | Cloud storage | Complete |
| 5 | Infrastructure as code | Complete |
| 6 | CI/CD pipeline | Complete |
| 7 | SRE: monitoring and alerting | Complete |
| Bonus | KVM / hypervisor (Used Colima since am on Mac Silicon) | Complete |

**Total time spent:** 8 hours


## Task 1:

Version control integration:

a)	Created Git repository for a simple web application. 

b)	I Built the application with Python (Flask) backed by a PostgreSQL database. 

c)	The Application exposes a basic REST API with a few end points. This enabled me to demonstrate a real service with real data.

d)	I then pushed the repository to GitHub for more organized tracking. 




Check out Git Commit history below:
![GitHub repository with the project files and commit history](docs/screenshots/task1-github-repo.png)

Repo linked to GitHub.

![git remote -v showing the GitHub origin](docs/screenshots/task1-git-remote.png)

Challenges:

   I didn’t encounter any challenges at this point but one needs to be keen not to hardcode sensitive information such as passwords, API keys, access credentials, and other secrets in application code or configuration files. These should instead be managed securely using environment variables, GitHub Actions Secrets, and appropriate IAM permissions.

AI Use:
     I used AI to Scaffold the Flask application and also the initial database schema before designing what will fit my need and give me solutions.



## Task 2:

Containerization with Docker:


a)	I used Python base image to write Dockerfile for the Flask Application.

b)	The container exposes port 5000.

c)	I used Docker Compose to wire the web application and PostgreSQL together.

d)	Established Volume for database persistence.

e)	Dedicated Bridge Network for the containers to communicate effectively.

This image below confirms the web server is live and running:


Browser open at http://16.192.109.188 showing the landing page 

![Custom landing page served from the Elastic IP](docs/screenshots/task3-landing-page.png)

Both containers report healthy, and a note created through the API is stored in Postgres and read back.

Attached below is docker Compose.yml:

![docker-compose.yml](docs/screenshots/task2-compose-file.png)

Docker compose ps:

![docker compose ps: both containers healthy](docs/screenshots/task2-compose-ps.png)

Container logs:

![Container logs showing Gunicorn and the health checks returning 200](docs/screenshots/task2-compose-logs.png)

The app answering on localhost:8000 (run on my Mac):

![App response on localhost:8000](docs/screenshots/task2-localhost-response.png)

GitHub Link to task 2: 

github.com/Eliab-K/savannah-devops-assessment 

Challenges:

  This one honestly ran smoothly but lets say frequent changes between my laptop IP and Wifi slowing me down a minute.

AI Use:

a)	AI provided the initial Python base image to write Dockerfile for the Flask Application.



## Task 3:

Cloud infrastructure:

 I deployed an EC2 instance on AWS IN eu-north-1 (Stockholm) running Amazon Linux 2023.
 The instance was configured with:

a)	An elastic IP for static public address.

b)	A security group allowing SSH (Port 22) from my IP. HTTP (port 80).

c)	Configured and enabled Nginx service.


Attached is EC2 Running instance:

The instance, running with 3/3 status checks:

![EC2 instance running](docs/screenshots/task3-instance-running.png)

The Elastic IP associated with the instance (the second, unassociated address in this view was released afterwards to avoid idle charges):

![Elastic IP addresses](docs/screenshots/task3-elastic-ip.png)

Security group rules (SSH from my IP only, HTTP from anywhere, default outbound):

![Security group inbound and outbound rules](docs/screenshots/task3-security-group-rules.png)

The security groups in the account (the default one and savannah-web-sg):

![Security groups list](docs/screenshots/task3-security-groups-list.png)

The landing page served by Nginx described below:

![Custom landing page served from the Elastic IP](docs/screenshots/task3-landing-page.png)

Checking the host firewall:

![firewall-cmd not found on the instance](docs/screenshots/task3-firewalld-check.png)

The Task 3 files pushed to GitHub:

![Task 3 pushed to GitHub](docs/screenshots/task3-git-push.png)

Summary for Task 3:

Item	Value

a) Instance name	savannah-web-server

b) Instance type	t3.micro (2 vCPU)

c) Operating system	Amazon Linux 2023

d) Availability zone	eu-north-1b

e) Static IP	Elastic IP 16.192.109.188, associated with the instance

f) Security group	savannah-web-sg

g) SSH key pair	savannah-devops-key

h) Status checks	3/3 passed


Challenges: 

No major challenge encountered on this orchestration as its straight forward…but one needs to be extra careful to ensure the security groups don’t over-permission privileges as this will pose a serious security risk.

AI Usage: 

Minimal, just to confirm everything looks good with no errors but also to ensure best practices are applied throughout all cloud integrations.



## Task 4:


Cloud Storage and Networking. 


I used Amazon S3 on AWS for cloud storage.

a)	Created an S3 bucket with versioning enabled.

b)	Blocked all public access.

c)	Created a bucket policy granting read access to the EC2 instance’s IAM  role only, thereby making good use of Principle of least privilege.

d)	Uploaded a file to it using AWS CLI.

e)	Retrieve the file using a pre-signed URL to demonstrate controlled access that’s private.


S3 Bucket creation and private retrieval Successfully completed as shown below:

![S3 bucket with the uploaded object](docs/screenshots/task4-s3-bucket.png)

File Successfully retrieved using pre-signed URL to demonstrate controlled access that’s private as shown below:

![CLI upload, download and cat of the file from the EC2 instance](docs/screenshots/task4-cli-upload-download.png)

![Object properties in the S3 console](docs/screenshots/task4-s3-object.png)

The Task 4 files pushed to GitHub:

![Task 4 pushed to GitHub](docs/screenshots/task4-git-push.png)


Challenges:

a)	Challenge in getting the IAM role trust relationship. Modifying policies and roles took longer than expected since set up included 3rd party tools and I needed a robust secure Storage and Networking system that meets DevOps Best Practices.

AI Usage:

a)	I wrote the bucket policy and IAM role trust document myself but AI assisted with CLI Syntax for generating pre-signed URLs. 



## Task 5:

Infrastructure as code:

 I used AWS CloudFormation to define and deploy the Infrastructure as Code. I believe Its therefore more cost effective than Terraform as unused resources are automatically rolled back and sometimes discarded, thereby saving on long run costs.

Template Provisions:

a)	VPC with Public and Private subnets across 2 Availability Zones.

b)	An Internet Gateway and Route Table.

c)	A Security Group with the same rules as Task 3.

d)	EC2 instance referencing the security group and the subnet.

e)	Elastic IP associated with the instance.


I opted for cloud formation since it automatically rolls back unused resources meaning its better in Savings.


CloudFormation stack status and out put:

![CloudFormation stack status and outputs](docs/screenshots/task5-stack-outputs.png)

Instance created by the stack:

![Instance created by the stack, running](docs/screenshots/task5-instance-running.png)

The Task 5 template pushed to GitHub:

![Task 5 pushed to GitHub](docs/screenshots/task5-git-push.png)

Challenges:

No major challenge but Access Key and Access tokens need to be handled carefully and stored in Secrets manager to ensure best practices and security of our infrastructure. Required so that I could use CLI to deploy the AWS resources using Cloud formation.


AI Usage: 
 
I had to restructure the networking section, add parameters and resolve the dependencies as AI only Provided the initial template skeleton.



## Task 6: 

CI/CD Pipeline

I implemented a GitHub Actions workflow to automate application deployment to my AWS EC2 instance.

The pipeline:

1. Triggers on pushes to the main branch.
2. Checks out the latest repository code.
3. Configures AWS credentials using GitHub Actions secrets.
4. Packages and uploads the deployment artifact to Amazon S3.
5. Connects to the EC2 instance through SSH.
6. Updates the application code and deploys the application using Docker Compose.

**Security considerations:**

a) AWS credentials and SSH keys are stored in GitHub Actions secrets.
b) Deployment artifacts are stored in S3.
c) Credentials are not hardcoded in the repository.

Best practices:

a)	Artifact are stored on S3 with versioning enabled.

b)	Secrets (SSH keys, AWS Credentials) are stored in GitHub Action secrets- Not stored in the repository.



Secrets are stored as GitHub Actions secrets as shown below:

![GitHub Actions secrets](docs/screenshots/task6-github-secrets.png)

The workflow file:

![deploy.yml](docs/screenshots/task6-deploy-workflow.png)

A successful Pipeline run:
![Successful pipeline run](docs/screenshots/task6-pipeline-success.png)

Docker on the instance, and the stack started by the pipeline:

![Docker running on the EC2 instance](docs/screenshots/task6-docker-on-instance.png)

docker compose up:

![docker compose up result](docs/screenshots/task6-compose-up.png)

Docker compose ps on the instance:

![docker compose ps on the instance](docs/screenshots/task6-compose-ps.png)

Same check, larger view:

![docker compose ps on the instance, larger view](docs/screenshots/task6-compose-ps-large.png)

The deployed app answering on the instance (this needed port 8000 opened in the security group):

![App response from the Elastic IP on port 8000](docs/screenshots/task6-app-response.png)

Challenges:

a)	No major challenge but extra caution should be taken to avoid repetitive failures due to systematic procedures set to ensure pipeline is robust, secure and reliable. This included modifications of several roles and policies to ensure everything runs well.

AI Usage:

a)	I wrote the deployment step but used AI to scp...to copy files directly, which I replaced with an ECR pull approach that’s cleaner without requiring me to copy credentials to the instance directly.


## Task 7:

SRE, monitoring and alerting:

I deployed Prometheus and Grafana as containers within the same Docker Compose stack, alongside cAdvisor for container-level metrics collection.

a)	Prometheus scrapes cAdvisor every 15 sec.

b)	Grafana is configured with Prometheus as its data source.

c)	I imported cAdvisor dashboard which provides CPU.memory,network and container info panels out of the box.

d)	I created custom alert rile in Grafana: Linked it to my private email, Kaykutah24@gmail.com. It alerts me when any container’s CPU usage exceeds 80% for more than 2 minutes, evaluated every 1 minute.

5 Containers looking healthy and good.


All 5 containers up on the instance:

![All five containers up on the instance](docs/screenshots/task7-compose-ps.png)

The stack starting, with the monitoring images pulled and built:

![docker compose up with Prometheus, Grafana and cAdvisor](docs/screenshots/task7-compose-up.png)


Prometheus targets: cAdvisor and Prometheus both up:

![Prometheus targets: cAdvisor and Prometheus both UP](docs/screenshots/task7-prometheus-targets.png)

Grafana reachable on port 3000:

![Grafana reachable on port 3000](docs/screenshots/task7-grafana-login.png)

Grafana data source pointing at prometheus:

![Grafana data source pointing at Prometheus](docs/screenshots/task7-grafana-datasource.png)

The data source test:

Grafana successfully queried the prometheus API:

![Grafana: successfully queried the Prometheus API](docs/screenshots/task7-prometheus-query-ok.png)

Importing the cAdvisor dashboard:

![Importing dashboard 14282](docs/screenshots/task7-dashboard-import.png)

![cAdvisor dashboard with live CPU and memory for all containers](docs/screenshots/task7-cadvisor-dashboard.png)

The container list panel:

![Containers info panel](docs/screenshots/task7-containers-info.png)

C) Alerting:

   1) Alert rule created: High Container CPU.
   2) Fires when CPU exceeds 80%.

![Alert rule query and 80% condition](docs/screenshots/task7-alert-rule.png)

   3) Evaluates every 1 minute.
   4) Pending period: 2 minutes.

![Alert rule preview: all containers normal](docs/screenshots/task7-alert-preview.png)

Notification to be forwarded to my email.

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


I set up the following Incidence Response Procedures.

REPORT SUMMARY:
1)	AI Reflection.

     I Used AI as an assist to ensure everything runs good with no exposed parameters that may cause security breaches. This is in line with DevOps best practices.

   a)	Task 1: Flask and PostgreSQL scaffold, schema boilerplate.

   b)	Task 2: Dockerfile structure.

   c)	Task 3: User data script draft.

   d)	Task 4: AWS CLI pre-signed URL syntax.

   e)	Task 5: CloudFormation template skeleton.

   f)	Task 6: GitHub Actions pipeline YAML draft.

   g)	Task 7: Prometheus scrape config, Grafana alert PromQL query.

   h) BONUS TASK: Attached below at the end of documentation.

2)	Tools used:

a)	I used the AWS assistant (Amazon Q) in the AWS Console for real-time infrastructure guidance.


3)	One example where AI improved my work:

   
During Task 7, I used AI to help write the Prometheus configuration for collecting container metrics from cAdvisor.
It helped me structure the configuration correctly and identify the required scrape settings.
I then tested the configuration and corrected a job-name mismatch that initially prevented the Grafana dashboard from displaying metrics.



4)	One example where AI output was wrong or unsafe In the user data script:

For Task 3, AI suggested chmod 777 on the Nginx web root directory. This would make the directory world-writable. Any process on  the instance could modify web content. 
    I caught it because I read every line before applying it, replaced it with 755, and noted it as an example of why you do not apply permissions you have not thought through.

5)	 Two decisions I made without AI:

a)	First, I chose eu-north-1 as my deployment region. AI would have defaulted to us-east-1. I chose Stockholm deliberately — lower latency for an East Africa-based team evaluating the submission, and a region I have worked in before, so I know its service availability.

b)	Secondly, I chose CloudFormation over Terraform for Task 5. AI tends to suggest Terraform because it is more commonly discussed. I chose CloudFormation because it is native to AWS, requires no state file management, and for a single-account deployment of this scope it is the simpler, more auditable choice.

6)	 One part I would struggle to fully defend:

   I would like to explore how AI-powered DevOps tools such as GitHub Copilot and AWS DevOps Guru can improve automation, monitoring, troubleshooting, and predictive incident detection in modern infrastructure.

   
My Conviction:
    Overall, this assessment has been a valuable learning experience, allowing me to apply my DevOps skills in a practical environment while identifying areas for further growth.
    I appreciate the opportunity and look forward to applying these skills to real-world infrastructure challenges, continuous improvement, and emerging technologies, particularly AI-driven DevOps.
  	 


## BONUS TASK:

Linux Virtualization and Hypervisor

1. **Implementation:**

I created and configured a Linux virtual machine on my Apple Silicon Mac using Colima, with Apple's Virtualization.framework (vz) as the underlying hypervisor.

I selected this approach because KVM is a Linux kernel-based virtualization technology and is not available as a native hypervisor on macOS.


2. **SSH access:** 


I accessed the Linux virtual machine using the standard OpenSSH client and the SSH configuration generated by Colima.

This confirmed that the VM was running and accessible remotely through SSH.

The screenshot shows the Ubuntu 24.04 OS, 2 CPUs and the memory the VM received:

![SSH session into the bonus VM](docs/screenshots/bonus-ssh-session.png)



3.**Hypervisor and Resource Allocation Evidence:**

The following screenshot shows the Colima VM configuration and the allocated resources.

![Hypervisor and resource allocation](docs/screenshots/bonus-hypervisor.png)


## CONCLUSION

Successfully implemented and validated a practical DevOps environment integrating Python, PostgreSQL, Docker, AWS infrastructure, CloudFormation, GitHub Actions CI/CD, Prometheus, Grafana and Linux virtualization.

Hopefully,this project demonstrates my ability to provision infrastructure, automate deployments, implement monitoring, troubleshoot technical issues and apply security best practices across the delivery lifecycle.

The implementation reflects DevOps skills and hands-on, automation-driven approach to building reliable, secure and maintainable infrastructure.


Best,

**Eng. Eliab Kisienya Kuta.**  

DevOps Engineer Candidate.
