# Developer Log Dashboard

## Overview
This is a local-only developer tool designed to provide a real-time telemetry viewer from Azure services. It aggregates and displays application-level logs (`logging.info`, `logging.warning`, `logging.error`) from the backend services.

## Prerequisites
* **Python 3.10+**
* **Azure CLI** installed & logged in
* VS Code with the **"Live Server"** (or equivalent) extension installed.
* The core infrastructure must already be deployed via Terraform.

## Setup & Execution Guide

### 1. Install Dependencies & Authenticate
Create a .venv, then:
```bash
pip install fastapi uvicorn azure-identity azure-monitor-query
az login
```

### 2. Retrieve the Target Workspace ID

Navigate to your local `infra/terraform` directory and run:
```bash
terraform output -raw log_workspace_id
```

### 3. Start the Backend API

Copy the example .env:
```
cp .env.example .env
```
Paste the Terraform output id here:
```
LOG_WORKSPACE_ID="<your-workspace-id-here>"
```
Start the FastAPI server:
```
uvicorn app:app --reload
```
### 4. Launch the Frontend
1. Open the `index.html` file in VS Code.
2. Right-click anywhere in the HTML file and select **"Open with Live Server"**.
3. Your default browser will open the dashboard. It will immediately begin fetching and rendering live logs from the cloud, automatically refreshing every 5 seconds.
