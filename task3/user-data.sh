#!/bin/bash
dnf update -y
dnf install -y nginx
cat > /usr/share/nginx/html/index.html << 'HTML'
<!DOCTYPE html>
<html>
<head><title>Savannah Informatics - DevOps Assessment</title></head>
<body>
  <h1>Savannah Informatics DevOps Assessment</h1>
  <p>Deployed on AWS EC2 · Task 3</p>
</body>
</html>
HTML
systemctl enable nginx
systemctl start nginx
