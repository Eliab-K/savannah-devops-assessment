# Task 4 - Cloud Storage and Networking

## S3 Bucket
- Bucket: savannah-devops-task4
- Region: eu-north-1
- Access: Private (IAM role-based, no public access)

## What was done
- Created S3 bucket via AWS CLI from EC2 instance
- Uploaded task4-sample.txt to the bucket
- Retrieved the file back using AWS CLI and verified contents
- Access controlled via IAM role (savannah-ec2-s3-role) attached to EC2 instance
  - No hardcoded credentials used
  - Role has AmazonS3FullAccess policy

## Commands used
aws s3 mb s3://savannah-devops-task4 --region eu-north-1
aws s3 cp task4-sample.txt s3://savannah-devops-task4/task4-sample.txt
aws s3 cp s3://savannah-devops-task4/task4-sample.txt retrieved-task4.txt
