# Deploying Document Extractor to AWS EC2 (Free Tier)

This guide will help you deploy your application to an AWS EC2 instance using Docker.

## Prerequisites
- An AWS Account (Free Tier eligible).
- `git` installed on your local machine (or use file upload).
- Your `.env` file with API keys.

## Step 1: Launch an EC2 Instance

1.  Log in to the **AWS Management Console**.
2.  Navigate to **EC2** and click **Launch Instance**.
3.  **Name**: `Document-Extractor-Server`
4.  **AMI**: Select **Amazon Linux 2** (Free tier eligible).
5.  **Instance Type**: Select **t2.micro** (Free tier eligible).
6.  **Key Pair**: Create a new key pair (ProjectKey.pem) or use an existing one. **Download and save this file securely!**
7.  **Network Settings**: 
    - Click "Edit".
    - Allow SSH traffic from "My IP".
    - Allow HTTP traffic from the internet.
    - Allow HTTPS traffic from the internet.
    - **Custom TCP Rule**: Add a rule for **Port 8501** (Source: Anywhere 0.0.0.0/0). This is crucial to access Streamlit.
8.  **Advanced Details** -> **User Data**: Copy and paste the content of `deployment/user_data.sh` into this box.
9.  Click **Launch Instance**.

## Step 2: Connect to your Instance

1.  Open your terminal.
2.  Navigate to where you saved your Key Pair (`.pem` file).
3.  Connect via SSH (replace `your-key.pem` and `public-ip` with your actual file name and EC2 public IP found in the console):
    ```bash
    ssh -i "your-key.pem" ec2-user@<your-ec2-public-ip>
    ```
    *Note: You might need to run `chmod 400 your-key.pem` if on Linux/Mac/WSL. On Windows CMD/PowerShell standard ssh usually works fine.*

## Step 3: Copy Your Code

Since this is a specific local folder, the easiest way is to copy your files securely from your local machine to the server using `scp`.

1.  **On your LOCAL machine** (open a new terminal window), navigate to your project folder:
    ```bash
    cd <path-to-your-project>
    ```
2.  Run the SCP command to upload files:
    ```bash
    scp -i "path\to\your-key.pem" -r . ec2-user@<your-ec2-public-ip>:/home/ec2-user/document-extractor
    ```
    *(If scp is not available, you can use FileZilla with SFTP protocol, using the same key file).*

## Step 4: Run the Application

1.  Go back to your **SSH terminal** (connected to EC2).
2.  Navigate to the folder:
    ```bash
    cd /home/ec2-user/document-extractor
    ```
3.  Create/Verify your `.env` file exists (scp might have skipped it if it's ignored):
    ```bash
    nano .env
    ```
    *Paste your API keys here (`GROQ_API_KEY=...` etc.). Press `Ctrl+O` then `Enter` to save, `Ctrl+X` to exit.*
    
4.  Start the application with Docker Compose:
    ```bash
    docker-compose up -d --build
    ```
    *This runs the app in "detached" mode (in the background).*

## Step 5: Access your App

Open your browser and visit:
`http://<your-ec2-public-ip>:8501`

**Congratulations! Your Document Extractor is now live.**

## Stopping/Restarting
- To stop: `docker-compose down`
- To view logs: `docker-compose logs -f`
