#!/bin/bash
# Update the installed packages and package cache from your instance
sudo yum update -y

# Install Docker
sudo amazon-linux-extras install docker -y
sudo service docker start
sudo usermod -a -G docker ec2-user

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Create app directory
mkdir -p /home/ec2-user/document-extractor
chown ec2-user:ec2-user /home/ec2-user/document-extractor

# Print installation finished
echo "Docker and Docker Compose installed successfully."
