# Azure Logic Apps – Automated Fee Reminder Workflow

## Objective

Automate the process of identifying students with outstanding fee payments and sending reminder emails.

## Workflow Components

### 1. Recurrence Trigger
- Frequency: Daily
- Interval: 1 day
- Time zone: India Standard Time
- Execution time: 9:00 AM

### 2. HTTP Action
- Method: GET
- Endpoint: `https://func-fee-management-api.azurewebsites.net/api/staff/pending-fees`
- Authentication: Managed Identity
- Audience: `api://<API_CLIENT_ID>`

The endpoint retrieves eligible students with pending fee payments.

### 3. For Each Action

Expression:

`@body('HTTP')?['students']`

The workflow iterates through the returned student records.

### 4. Gmail – Send an Email (V2)

For each student, the workflow dynamically populates:
- Recipient email
- Student name and ID
- Total fee
- Amount paid
- Outstanding amount
- Due date

### Execution Flow

Recurrence → HTTP → For Each → Gmail Send Email

## Security

The Logic App uses its system-assigned Managed Identity to authenticate with the Azure Function API. The Function validates the token and checks the identity against the configured Logic App object ID.

## Result

Students with eligible outstanding payments receive automated email reminders without requiring manual intervention.