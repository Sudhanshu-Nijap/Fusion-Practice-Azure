# Azure Fee Management System

## 1. Project Overview

The Azure Fee Management System is a cloud-native application developed using Microsoft Azure services to manage student fee records, provide secure API access, and automate fee payment reminders.

The system allows students to view their own fee details, administrators to manage student fee records, and the administration to send automated reminders for outstanding payments.

## 2. Technologies Used

| Technology           | Purpose                                               |
| -------------------- | ----------------------------------------------------- |
| Azure Functions      | Backend APIs and fee management logic                 |
| Azure SQL Database   | Stores student and fee information                    |
| Azure Logic Apps     | Automates fee reminder emails                         |
| Azure API Management | API gateway, subscription keys and rate limiting      |
| Microsoft Entra ID   | Authentication and role-based access control          |
| Managed Identity     | Secure service-to-service and database authentication |
| Application Insights | Application monitoring and performance analysis       |
| Gmail Connector      | Sends student fee reminder emails                     |

## 3. Architecture Overview

The application follows this architecture:

1. Students and administrators access the APIs through Azure API Management.
2. API Management applies subscription-key validation and rate limiting.
3. Azure Functions validates Microsoft Entra ID access tokens and checks user roles.
4. Azure Functions connects to Azure SQL Database using Managed Identity.
5. Students retrieve their own fee details, while authorized administrators can view and update fee records.
6. Azure Logic Apps runs daily at 9:00 AM IST and calls the pending-fees endpoint.
7. The Logic App processes the returned student records and sends reminder emails through Gmail.
8. Application Insights monitors API requests, response times and exceptions.

### APIM Request & Authentication Architecture

![Azure API Management (APIM) Architecture](./Diagrams/1-api-authentication-flow.png)

## 4. Main Features

### Student Features

- View personal fee details.
- Check total fee, paid amount and outstanding amount.
- View payment status and due date.
- Receive automated fee reminders.

### Administrator Features

- Retrieve individual student fee records.
- Update student payment information.
- View fee analytics.
- Retrieve students with pending payments.

### Security Features

- Microsoft Entra ID authentication.
- Student and FeeAdmin application roles.
- Student-specific record access using Entra Object ID.
- Managed Identity for Azure SQL connectivity.
- Managed Identity authentication for Logic App requests.
- API subscription keys and rate limiting through API Management.

### Monitoring

- API request monitoring.
- API success and failure tracking.
- Response-time analysis.
- Exception monitoring.
- Application Insights workbook dashboard.

![Monitoring Architecture](./Diagrams/2-monitoring-observability-flow.png)

## 5. API Endpoints

The following routes are implemented in Azure Functions:

| Method | Endpoint                      | Purpose                                  |
| ------ | ----------------------------- | ---------------------------------------- |
| GET    | `/api/health`                 | Health check                             |
| GET    | `/api/fees/{studentId}`       | Student fee details                      |
| GET    | `/api/staff/fees/{studentId}` | Administrator fee details                |
| PUT    | `/api/staff/fees/{studentId}` | Update student fee payment               |
| GET    | `/api/staff/pending-fees`     | Retrieve students eligible for reminders |
| GET    | `/api/staff/analytics`        | Fee analytics                            |

The student endpoint checks the authenticated user's identity against the student's Entra Object ID. Administrator operations require the FeeAdmin role. The pending-fees endpoint authorizes the Logic App's Managed Identity.

## 6. Database

Azure SQL Database is used to store:

- Student information.
- Administrator information.
- Total and paid fee amounts.
- Payment due dates.
- Entra Object ID mappings.

SQL scripts for database setup, views, indexes, permissions, verification and analytics are available in the `01-Database` folder.

## 7. Automated Fee Reminder Workflow

The Logic App runs every day at 9:00 AM Indian Standard Time.

**Workflow:**

Recurrence → HTTP → For Each → Gmail Send Email

The HTTP action calls the Azure Function pending-fees endpoint using Managed Identity authentication. The For Each action processes each eligible student, and Gmail sends a personalized fee reminder containing the student's fee information.

![Automated Fee Reminder Flow](./Diagrams/3-automated-fee-reminder-flow.png)

![Azure Logic Apps Designer Workflow](./Diagrams/logic-app-designer-workflow.png)

## 8. Project Folder Structure

- `Database/` – SQL scripts and database configuration.
- `Diagrams/` – Architecture and process diagrams.
- `Azure-Functions/` – Python backend source code and configuration.
- `Logic-Apps/` – Logic App workflow definition and email template.
- `Deployment-Guide.md` – Azure deployment instructions.

## 9. Azure Resources

| Resource             | Name                       |
| -------------------- | -------------------------- |
| Resource Group       | `rg-fee-management`        |
| SQL Server           | `sqlserver-fee-management` |
| SQL Database         | `sqldb-fee-management`     |
| Function App         | `func-fee-management-api`  |
| API Management       | `apimfee-management`       |
| Storage Account      | `feemanagementstg2026`     |
| Logic App            | `logic-fee-reminders`      |
| Application Insights | `func-fee-management-api`  |

Region: Central India.

## 10. Deployment

Refer to `Deployment-Guide.md` for the detailed steps to configure and deploy the Azure SQL Database, Azure Functions, Microsoft Entra ID, API Management and Logic App.

---

**Project:** Azure Fee Management System
**Platform:** Microsoft Azure
**Backend:** Python – Azure Functions
