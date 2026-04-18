import os
from fastapi import FastAPI
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware
from azure.identity import DefaultAzureCredential
from azure.monitor.query import LogsQueryClient, LogsQueryStatus
from datetime import timedelta

app = FastAPI()

load_dotenv()

# Allow VS Code Live Server to communicate with this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For local dev only
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/logs")
def get_logs():
    workspace_id = os.getenv("LOG_WORKSPACE_ID")
    if not workspace_id:
        return {"error": "LOG_WORKSPACE_ID environment variable not set. Please export it."}

    try:
        # Uses your active 'az login' session credentials
        credential = DefaultAzureCredential()
        client = LogsQueryClient(credential)

        # Updated KQL Query
        query = """
        AppTraces
        | where SeverityLevel >= 1
        | extend Category = tostring(Properties["Category"])
        // 1. Filter out Azure SDK and Durable Functions noise
        | where Category !startswith "azure" and Category !startswith "Azure"
        | where Category !startswith "DurableTask."
        // 2. Block all framework noise EXCEPT the 'Host.Results' (which logs "Executed")
        | where Category !startswith "Host." or Category == "Host.Results"
        // 3. Drop the specific messages
        | where Message !startswith "Executing '"
        | where Message !startswith "Response"
        | where Message !startswith "Request"
        | where Message !startswith "HTTP"
        | where Message !startswith "DefaultAzureCredential"
        | where Message !startswith "ManagedIdentityCredential"
        | where Message !startswith "No environment"
        // 4. Flag custom script logs (anything that isn't a Host log is your code)
        | extend IsUserLog = iif(Category !startswith "Host.", true, false)
        | project TimeGenerated, AppRoleName, SeverityLevel, Message, IsUserLog
        | order by TimeGenerated desc
        | limit 100
        """

        response = client.query_workspace(
            workspace_id=workspace_id,
            query=query,
            timespan=timedelta(hours=2)
        )
        
        if response.status == LogsQueryStatus.SUCCESS:
            logs = []
            for row in response.tables[0].rows:
                logs.append({
                    "timestamp": row[0].isoformat() if row[0] else "",
                    "service": row[1] or "unknown",
                    "severity": row[2],
                    "message": row[3],
                    "is_user_log": row[4]  # Capture the new boolean flag
                })
            return {"logs": logs}
        else:
            return {"error": "Failed to execute KQL query against workspace."}
    except Exception as e:
        return {"error": str(e)}