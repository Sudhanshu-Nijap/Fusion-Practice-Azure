# Azure Fee Management System
# Step-by-Step Deployment Guide

## 1. Introduction

This document explains the step-by-step deployment of the Azure Fee Management System using Microsoft Azure services.

The application provides secure APIs for student fee management, administrator operations, automated fee reminders and application monitoring.

### Technologies Used

- Azure SQL Database
- Azure Functions (Python 3.12)
- Azure API Management
- Microsoft Entra ID
- Azure Logic Apps
- Azure Storage Account
- Application Insights
- Gmail Connector

---

## 2. Prerequisites

Before starting deployment, ensure the following are available:

### Azure Requirements
- Active Microsoft Azure subscription.
- Access to Azure Portal.
- Permission to create and configure Azure resources.

### Local Development Requirements
- Python 3.12
- Visual Studio Code
- Azure Functions Core Tools v4
- Azure CLI
- Postman
- Microsoft ODBC Driver 18 for SQL Server
- Python virtual environment

---

## 3. Create Azure Resources

### Step 1: Create Resource Group

1. Open Azure Portal.
2. Search for Resource Groups.
3. Select Create.
4. Enter the following details:

| Setting | Value |
|---|---|
| Resource Group | rg-fee-management |
| Region | Central India |

5. Select Review + Create.
6. Select Create.

All project resources are organized under this resource group.

### Step 2: Create Azure SQL Database

1. Search for SQL databases.
2. Select Create.
3. Create a new SQL Server.
4. Configure the database:

| Setting | Value |
|---|---|
| Server | sqlserver-fee-management |
| Database | sqldb-fee-management |
| Region | Central India |
| Compute | General Purpose – Serverless |
| Hardware | Standard-series Gen5 |
| vCores | 1 |
| Maximum Storage | 32 GB |

5. Configure the SQL administrator.
6. Complete database creation.
7. Configure firewall access for development and deployment.

### Step 3: Create Storage Account

1. Search for Storage Accounts.
2. Select Create.
3. Configure:

| Setting | Value |
|---|---|
| Name | feemanagementstg2026 |
| Region | Central India |
| Performance | Standard |
| Redundancy | LRS |
| Account Kind | StorageV2 |
| Minimum TLS | TLS 1.2 |
| Public Blob Access | Disabled |

4. Review and create the storage account.

### Step 4: Create Azure Function App

1. Search for Function Apps.
2. Select Create.
3. Configure:

| Setting | Value |
|---|---|
| Name | func-fee-management-api |
| Runtime Stack | Python |
| Version | Python 3.12 |
| Runtime | Functions v4 |
| Operating System | Linux |
| Hosting Plan | Consumption |
| Region | Central India |

4. Select the previously created storage account.
5. Complete Function App creation.

### Step 5: Create API Management

1. Search for API Management Services.
2. Select Create.
3. Configure:

| Setting | Value |
|---|---|
| Name | apimfee-management |
| Organization | Fee Management System |
| Region | Central India |
| Pricing Tier | Consumption |

4. Complete deployment.

### Step 6: Create Logic App

1. Search for Logic Apps.
2. Select Create.
3. Choose the Stateful workflow type.
4. Configure:

| Setting | Value |
|---|---|
| Name | logic-fee-reminders |
| Resource Group | rg-fee-management |
| Region | Central India |
| Workflow Type | Stateful |
| Hosting | Consumption |

5. Complete deployment.

### Step 7: Configure Application Insights

The Application Insights resource is named:

`func-fee-management-api`

It is connected to the Azure Function App for monitoring requests, response times and application exceptions.

---

## 4. Configure Azure SQL Database

Open the SQL Database Query Editor and execute the SQL scripts in the following order.

| Script | Purpose |
|---|---|
| 01_create_tables.sql | Creates Students and Administrators tables |
| 02_create_views.sql | Creates fee details view |
| 03_create_indexes.sql | Creates indexes for database queries |
| 04_database_permissions.sql | Configures Function App database permissions |
| 05_verification_queries.sql | Verifies database records and fee status |
| 06_analytics_queries.sql | Runs fee analytics queries |

### Database Tables

#### Students

Stores:
- StudentID
- Name
- Email
- Course
- TotalFee
- PaidAmount
- DueDate
- EntraObjectID

#### Administrators

Stores:
- AdminID
- Name
- Email
- Role

### Configure Managed Identity Access

1. Open the Function App.
2. Navigate to Identity.
3. Enable System Assigned Managed Identity.
4. Save the configuration.
5. Open SQL Server Query Editor using an authorized Microsoft Entra administrator.
6. Create a database user for the Function App managed identity.

Execute:

```sql
CREATE USER [func-fee-management-api]
FROM EXTERNAL PROVIDER;

ALTER ROLE db_datareader
ADD MEMBER [func-fee-management-api];

ALTER ROLE db_datawriter
ADD MEMBER [func-fee-management-api];
```

This allows the Function App to read and update database records without storing SQL passwords in the application.

---

## 5. Configure Microsoft Entra ID

### Step 1: Create App Registration

1. Open Microsoft Entra ID.
2. Navigate to App registrations.
3. Select New registration.
4. Enter the name:

`FeeManagementAPI`

5. Register the application.

### Step 2: Configure API Scope

1. Open Expose an API.
2. Configure the Application ID URI.
3. Add the delegated scope:

`access_as_user`

### Step 3: Configure Application Roles

Create the following application roles:

- Student
- FeeAdmin

These roles control access to student and administrator operations.

### Step 4: Configure User Assignments

1. Open Enterprise Applications.
2. Select the FeeManagementAPI application.
3. Navigate to Users and Groups.
4. Assign the Student role to student accounts.
5. Assign the FeeAdmin role to administrator accounts.

### Step 5: Configure Student Identity Mapping

Store the corresponding Microsoft Entra Object ID in the Students table.

The backend compares the authenticated user's Object ID with the student's EntraObjectID to restrict students to their own fee records.

---

## 6. Deploy Azure Functions

### Step 1: Prepare Project Structure

The backend project contains:

```text
fee-management-backend/
│
├── function_app.py
├── auth.py
├── requirements.txt
├── host.json
├── local.settings.json
│
└── database/
    └── db.py
```

### Step 2: Create Python Environment

Open the backend folder in the terminal.

Execute:

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### Step 3: Configure Application Settings

Configure the required local settings:

- FUNCTIONS_WORKER_RUNTIME
- AzureWebJobsStorage
- TENANT_ID
- API_CLIENT_ID
- LOGIC_APP_OBJECT_ID

For local development, AzureWebJobsStorage uses the configured local storage emulator.

For deployment, configure the Azure Function App's application settings separately.

### Step 4: Configure Database Connectivity

The `database/db.py` file uses:

- DefaultAzureCredential
- Azure Identity
- pyodbc
- ODBC Driver 18 for SQL Server

The Function App obtains an Azure SQL access token through its Managed Identity.

### Step 5: Test Locally

Start the Function App:

```bash
func start
```

Test the health endpoint:

```text
http://localhost:7071/api/health
```

Verify the following endpoints:

| Method | Endpoint |
|---|---|
| GET | /api/health |
| GET | /api/fees/{studentId} |
| GET | /api/staff/fees/{studentId} |
| PUT | /api/staff/fees/{studentId} |
| GET | /api/staff/pending-fees |
| GET | /api/staff/analytics |

### Step 6: Deploy to Azure

Authenticate with Azure:

```bash
az login
```

Deploy the application:

```bash
func azure functionapp publish func-fee-management-api
```

### Step 7: Configure Function App Settings

In Azure Portal:

1. Open Function App.
2. Navigate to Environment Variables or Configuration.
3. Add the required application settings.
4. Configure the Logic App managed identity object ID.
5. Save and restart the Function App if required.

### Step 8: Verify Deployment

Open:

`https://func-fee-management-api.azurewebsites.net/api/health`

Verify that the Function App returns a successful health response.

---

## 7. Configure Azure API Management

### Step 1: Import Azure Functions API

1. Open API Management.
2. Navigate to APIs.
3. Select Add API.
4. Import the Function App API.
5. Configure:

| Setting | Value |
|---|---|
| Display Name | func-fee-management-api |
| API URL Suffix | func-fee-management-api |
| Web Service URL | https://func-fee-management-api.azurewebsites.net |

### Step 2: Configure Subscription Key

Enable subscription key requirement for API requests.

Use the header:

`Ocp-Apim-Subscription-Key`

### Step 3: Configure Rate Limiting

Open the API's inbound policy editor.

Configure:

```xml
<policies>
    <inbound>
        <base />
        <rate-limit calls="10" renewal-period="60" />
    </inbound>
    <backend>
        <base />
    </backend>
    <outbound>
        <base />
    </outbound>
    <on-error>
        <base />
    </on-error>
</policies>
```

This limits requests to 10 calls per minute for the configured API policy.

### Step 4: Configure Analytics API Operation

Create the following operation:

| Setting | Value |
|---|---|
| Display Name | Get Fee Analytics |
| Method | GET |
| Frontend URL | /staff/analytics |

Configure the operation rewrite policy:

```xml
<policies>
    <inbound>
        <base />
        <rewrite-uri template="/api/staff/analytics" />
    </inbound>
    <backend>
        <base />
    </backend>
    <outbound>
        <base />
    </outbound>
    <on-error>
        <base />
    </on-error>
</policies>
```

### Step 5: Test API Management

Example endpoint:

`https://apimfee-management.azure-api.net/func-fee-management-api/staff/analytics`

Provide the subscription key and the required Bearer access token.

API Management validates the subscription key and applies rate limiting. The Function App validates the Entra ID token and application roles.

### APIM Architecture Diagram

![Azure API Management (APIM) Architecture](./Diagrams/1-api-authentication-flow.png)

---

## 8. Configure Azure Logic Apps

### Step 1: Enable Managed Identity

1. Open `logic-fee-reminders`.
2. Navigate to Identity.
3. Enable System Assigned Managed Identity.
4. Save the configuration.
5. Copy the Managed Identity Object ID.

### Step 2: Configure Function App Authorization

Add the Logic App Managed Identity Object ID to the Function App setting:

`LOGIC_APP_OBJECT_ID`

The pending-fees endpoint uses this value to authorize the Logic App.

### Step 3: Configure Recurrence Trigger

Open the Logic App Designer and add Recurrence.

Configure:

| Setting | Value |
|---|---|
| Frequency | Day |
| Interval | 1 |
| Time Zone | India Standard Time |
| Hour | 9 |
| Minute | 0 |

### Step 4: Configure HTTP Action

Add an HTTP action.

| Setting | Value |
|---|---|
| Method | GET |
| URI | https://func-fee-management-api.azurewebsites.net/api/staff/pending-fees |
| Authentication | Managed Identity |
| Audience | api://<API_CLIENT_ID>  |

### Step 5: Configure For Each

Use the expression:

```text
@body('HTTP')?['students']
```

This processes every student returned by the pending-fees endpoint.

### Step 6: Configure Gmail Connector

1. Add Gmail – Send an email (V2).
2. Connect the Gmail account.
3. Configure the recipient dynamically:

```text
@items('For_each')?['email']
```

4. Configure the subject:

`Fee Payment Reminder – Fee Management System`

5. Configure the email body using the dynamic student details.

### Step 7: Test Workflow

1. Ensure eligible pending-fee records exist.
2. Run the Logic App manually for testing.
3. Open Run History.
4. Verify successful execution of HTTP, For Each and Gmail actions.
5. Check the recipient's Gmail inbox.

The workflow is configured to run daily at 9:00 AM IST.

### Logic App Workflow Architecture & Designer View

![Automated Fee Reminder Flow](./Diagrams/3-automated-fee-reminder-flow.png)

![Azure Logic Apps Designer Workflow](./Diagrams/logic-app-designer-workflow.png)

---

## 9. Configure Application Insights

Application Insights is used to monitor the Function App.

### Monitoring Architecture Diagram

![Monitoring Architecture](./Diagrams/2-monitoring-observability-flow.png)

### Step 1: Connect Application Insights

1. Open Function App.
2. Navigate to Application Insights.
3. Connect the Application Insights resource.
4. Verify that telemetry is being collected.

### Step 2: Monitor API Requests

Use the following KQL query:

```kusto
requests
| summarize TotalRequests = count()
    by bin(timestamp, 1h)
| order by timestamp asc
```

### Step 3: Monitor Failed Requests

```kusto
requests
| where success == false
| summarize FailedRequests = count()
```

### Step 4: Monitor Response Time

```kusto
requests
| summarize
    AverageResponseTimeMs = round(avg(duration), 2)
```

### Step 5: Monitor Exceptions

```kusto
exceptions
| summarize TotalExceptions = count()
```

### Step 6: Create Workbook Dashboard

Create a workbook named:

`Fee Management System – Insights Dashboard`

Add visualizations for:

- Total API requests
- API success and failure
- Average response time
- API endpoint distribution
- Application exceptions

![API Success Rate and Response Time](./Diagrams/insights-1-success-rate-and-response-time.png)

![API Traffic Over Time and Most Frequently Used APIs](./Diagrams/insights-2-traffic-and-top-apis.png)

![Failed API Requests and Application Exceptions](./Diagrams/insights-3-failed-requests-and-exceptions.png)

![HTTP Status Code Distribution](./Diagrams/insights-4-http-status-distribution.png)

---

## 10. End-to-End Testing

Use Postman to test the deployed application.

### Test 1: Health Check

```http
GET /api/health
```

Expected: HTTP 200.

### Test 2: Student Fee Retrieval

```http
GET /api/fees/1002
```

Provide a valid Student access token.

Expected: HTTP 200 with the student's own fee details.

### Test 3: Unauthorized Student Access

Attempt to retrieve another student's record using the first student's token.

Expected: HTTP 403.

### Test 4: Administrator Fee Retrieval

```http
GET /api/staff/fees/1002
```

Provide a valid FeeAdmin token.

Expected: HTTP 200.

### Test 5: Administrator Fee Update

```http
PUT /api/staff/fees/1002
```

Example request body:

```json
{
    "paidAmount": 70000
}
```

Expected: HTTP 200 with the updated payment information.

### Test 6: Unauthorized Admin Operation

Attempt an administrative operation using a Student token.

Expected: HTTP 403.

### Test 7: API Rate Limiting

Send more than 10 requests within the configured 60-second window.

Expected: HTTP 429 after the configured request limit is exceeded.

### Test 8: Automated Reminder

Verify the Logic App execution and check whether the reminder email was successfully delivered.

### Test 9: Analytics

Call the analytics API using an authorized administrator token.

Expected: HTTP 200 with fee summary information.

---

## 11. Scalability Validation

The assignment targets at least 5,000 student records.

The current development database contains 20 sample student records.

To validate the scalability target:

1. Prepare a SQL script to generate or insert 5,000 unique student records.
2. Verify that all records are inserted successfully.
3. Execute queries for pending and overdue fees.
4. Test student and administrator API operations.
5. Record query execution time and API response time.
6. Review resource utilization and application telemetry.

The scalability target should only be marked complete after the 5,000-record test has been executed and verified.

---

## 12. Deployment Summary

The following Azure resources are used in the implementation:

| Azure Resource | Resource Name |
|---|---|
| Resource Group | rg-fee-management |
| SQL Server | sqlserver-fee-management |
| SQL Database | sqldb-fee-management |
| Storage Account | feemanagementstg2026 |
| Function App | func-fee-management-api |
| API Management | apimfee-management |
| Logic App | logic-fee-reminders |
| Application Insights | func-fee-management-api |

**Deployment Region:** Central India

## 13. Security Considerations

- Do not store passwords or client secrets in source code.
- Keep local.settings.json out of public source repositories.
- Use Managed Identity for Azure service authentication.
- Use Microsoft Entra ID for API authentication and role authorization.
- Restrict student access to their own records.
- Require administrator roles for administrative operations.
- Protect API Management endpoints using subscription keys and rate limiting.

## 14. Conclusion

The Azure Fee Management System combines Azure Functions, Azure SQL Database, API Management, Microsoft Entra ID and Logic Apps to provide secure fee management and automated payment reminders.

Application Insights provides monitoring and visibility into application performance.

This deployment guide documents the resource configuration, application deployment, security setup, workflow automation and testing process required to reproduce the solution.