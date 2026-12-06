from auth import authorize
import azure.functions as func
import json
import logging
import os
from datetime import date
from database.db import get_connection
from decimal import Decimal, InvalidOperation


app = func.FunctionApp(
    http_auth_level=func.AuthLevel.ANONYMOUS
)


# Health Check API

@app.route(route="health", methods=["GET"])
def health(req: func.HttpRequest) -> func.HttpResponse:

    response = {
        "success": True,
        "message": "Fee Management API is running!",
        "service": "Azure Functions",
        "status": "Healthy"
    }

    return func.HttpResponse(
        json.dumps(response),
        status_code=200,
        mimetype="application/json"
    )


# Student: View Own Fee Details

@app.route(route="fees/{studentId}", methods=["GET"])
def get_student_fee(req: func.HttpRequest) -> func.HttpResponse:

    claims, error = authorize(req, ["Student"])

    if error:
        return error

    object_id = claims.get("oid")

    if not object_id:
        return func.HttpResponse(
            "User identity not found.",
            status_code=401
        )

    student_id = req.route_params.get("studentId")

    try:
        student_id = int(student_id)
    except (ValueError, TypeError):
        return func.HttpResponse(
            json.dumps({
                "success": False,
                "message": "Invalid Student ID"
            }),
            status_code=400,
            mimetype="application/json"
        )

    connection = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT StudentID, Name, Course, TotalFee,
                   PaidAmount, DueDate
            FROM Students
            WHERE StudentID = ?
            AND EntraObjectID = ?
        """, (student_id, object_id))

        student = cursor.fetchone()

        if student is None:
            return func.HttpResponse(
                json.dumps({
                    "success": False,
                    "message": "Access denied. You can only view your own fee details."
                }),
                status_code=403,
                mimetype="application/json"
            )

        total_fee = float(student[3])
        paid_amount = float(student[4])
        due_date = student[5]

        remaining_fee = total_fee - paid_amount

        if paid_amount >= total_fee:
            status = "Paid"
        elif due_date < date.today():
            status = "Overdue"
        elif paid_amount > 0:
            status = "Partially Paid"
        else:
            status = "Pending"

        response = {
            "success": True,
            "studentId": student[0],
            "name": student[1],
            "course": student[2],
            "totalFee": total_fee,
            "paidAmount": paid_amount,
            "remainingFee": remaining_fee,
            "dueDate": due_date.isoformat(),
            "status": status
        }

        return func.HttpResponse(
            json.dumps(response),
            status_code=200,
            mimetype="application/json"
        )

    except Exception:
        logging.exception("Student GET failed")

        return func.HttpResponse(
            json.dumps({
                "success": False,
                "message": "Internal server error"
            }),
            status_code=500,
            mimetype="application/json"
        )

    finally:
        if connection:
            connection.close()


# Admin: View Student Fee Details

@app.route(route="staff/fees/{studentId}", methods=["GET"])
def admin_get_student_fee(req: func.HttpRequest) -> func.HttpResponse:

    claims, error = authorize(req, ["FeeAdmin"])

    if error:
        return error

    student_id = req.route_params.get("studentId")
    connection = None

    try:
        student_id = int(student_id)

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT StudentID, Name, Course, TotalFee,
                   PaidAmount, DueDate
            FROM Students
            WHERE StudentID = ?
        """, (student_id,))

        student = cursor.fetchone()

        if student is None:
            return func.HttpResponse(
                json.dumps({
                    "success": False,
                    "message": "Student not found"
                }),
                status_code=404,
                mimetype="application/json"
            )

        total_fee = Decimal(str(student[3]))
        paid_amount = Decimal(str(student[4]))
        remaining_fee = total_fee - paid_amount
        due_date = student[5]

        if paid_amount >= total_fee:
            status = "Paid"
        elif due_date < date.today():
            status = "Overdue"
        elif paid_amount > 0:
            status = "Partially Paid"
        else:
            status = "Pending"

        response = {
            "success": True,
            "studentId": student[0],
            "name": student[1],
            "course": student[2],
            "totalFee": float(total_fee),
            "paidAmount": float(paid_amount),
            "remainingFee": float(remaining_fee),
            "dueDate": due_date.isoformat(),
            "status": status
        }

        return func.HttpResponse(
            json.dumps(response),
            status_code=200,
            mimetype="application/json"
        )

    except ValueError:
        return func.HttpResponse(
            json.dumps({
                "success": False,
                "message": "Invalid Student ID"
            }),
            status_code=400,
            mimetype="application/json"
        )

    except Exception:
        logging.exception("Admin GET failed")

        return func.HttpResponse(
            json.dumps({
                "success": False,
                "message": "Internal server error"
            }),
            status_code=500,
            mimetype="application/json"
        )

    finally:
        if connection:
            connection.close()


# Admin: Update Student Fee Payment

@app.route(route="staff/fees/{studentId}", methods=["PUT"])
def admin_update_student_fee(req: func.HttpRequest) -> func.HttpResponse:

    claims, error = authorize(req, ["FeeAdmin"])

    if error:
        return error

    student_id = req.route_params.get("studentId")
    connection = None

    try:
        student_id = int(student_id)

        try:
            body = req.get_json()
            paid_amount = Decimal(str(body["paidAmount"]))

        except (ValueError, KeyError, TypeError, InvalidOperation):
            return func.HttpResponse(
                json.dumps({
                    "success": False,
                    "message": "Provide a valid paidAmount in the JSON body"
                }),
                status_code=400,
                mimetype="application/json"
            )

        if not paid_amount.is_finite() or paid_amount < 0:
            return func.HttpResponse(
                json.dumps({
                    "success": False,
                    "message": "Paid amount must be a valid non-negative number"
                }),
                status_code=400,
                mimetype="application/json"
            )

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT TotalFee
            FROM Students
            WHERE StudentID = ?
        """, (student_id,))

        student = cursor.fetchone()

        if student is None:
            return func.HttpResponse(
                json.dumps({
                    "success": False,
                    "message": "Student not found"
                }),
                status_code=404,
                mimetype="application/json"
            )

        total_fee = Decimal(str(student[0]))

        if paid_amount > total_fee:
            return func.HttpResponse(
                json.dumps({
                    "success": False,
                    "message": "Paid amount cannot exceed total fee",
                    "totalFee": float(total_fee)
                }),
                status_code=400,
                mimetype="application/json"
            )

        cursor.execute("""
            UPDATE Students
            SET PaidAmount = ?
            WHERE StudentID = ?
        """, (str(paid_amount), student_id))

        connection.commit()

        remaining_fee = total_fee - paid_amount

        cursor.execute("""
            SELECT DueDate
            FROM Students
            WHERE StudentID = ?
        """, (student_id,))

        due_date = cursor.fetchone()[0]

        if paid_amount >= total_fee:
            status = "Paid"
        elif due_date < date.today():
            status = "Overdue"
        elif paid_amount > 0:
            status = "Partially Paid"
        else:
            status = "Pending"

        response = {
            "success": True,
            "message": "Student fee record updated successfully",
            "studentId": student_id,
            "totalFee": float(total_fee),
            "paidAmount": float(paid_amount),
            "remainingFee": float(remaining_fee),
            "status": status
        }

        return func.HttpResponse(
            json.dumps(response),
            status_code=200,
            mimetype="application/json"
        )

    except ValueError:
        return func.HttpResponse(
            json.dumps({
                "success": False,
                "message": "Invalid Student ID"
            }),
            status_code=400,
            mimetype="application/json"
        )

    except Exception:
        if connection:
            connection.rollback()

        logging.exception("Admin UPDATE failed")

        return func.HttpResponse(
            json.dumps({
                "success": False,
                "message": "Internal server error"
            }),
            status_code=500,
            mimetype="application/json"
        )

    finally:
        if connection:
            connection.close()


# Logic App: Get Students Requiring Fee Reminders

@app.route(route="staff/pending-fees", methods=["GET"])
def get_pending_fee_reminders(req: func.HttpRequest) -> func.HttpResponse:

    logic_app_object_id = os.getenv("LOGIC_APP_OBJECT_ID")

    if not logic_app_object_id:
        return func.HttpResponse(
            "Logic App identity configuration is missing.",
            status_code=500
        )

    claims, error = authorize(
        req,
        ["FeeAdmin"],
        allowed_object_id=logic_app_object_id
    )

    if error:
        return error

    connection = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT StudentID, Name, Email, TotalFee,
                   PaidAmount, DueDate
            FROM Students
            WHERE PaidAmount < TotalFee
              AND DueDate <= DATEADD(
                  DAY, 7, CAST(GETDATE() AS DATE)
              )
            ORDER BY DueDate ASC
        """)

        rows = cursor.fetchall()
        today = date.today()
        students = []

        for row in rows:
            remaining_fee = float(row.TotalFee - row.PaidAmount)

            if row.DueDate < today:
                status = "Overdue"
            elif row.PaidAmount > 0:
                status = "Partially Paid"
            else:
                status = "Pending"

            students.append({
                "studentId": row.StudentID,
                "name": row.Name,
                "email": row.Email,
                "totalFee": float(row.TotalFee),
                "paidAmount": float(row.PaidAmount),
                "remainingFee": remaining_fee,
                "dueDate": row.DueDate.isoformat(),
                "status": status
            })

        cursor.close()

        return func.HttpResponse(
            json.dumps({
                "success": True,
                "count": len(students),
                "students": students
            }),
            status_code=200,
            mimetype="application/json"
        )

    except Exception:
        logging.exception("Failed to retrieve pending fee reminders")

        return func.HttpResponse(
            json.dumps({
                "success": False,
                "message": "Internal server error"
            }),
            status_code=500,
            mimetype="application/json"
        )

    finally:
        if connection:
            connection.close()



# --------------------------------------------------
# Admin: Business Analytics Dashboard
# --------------------------------------------------

@app.route(route="staff/analytics", methods=["GET"])
def get_fee_analytics(req: func.HttpRequest) -> func.HttpResponse:

    # Only Fee Administrators can access business analytics
    claims, error = authorize(req, ["FeeAdmin"])

    if error:
        return error

    connection = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        # 1. Overall fee statistics
        cursor.execute("""
            SELECT
                COUNT(*) AS TotalStudents,
                COALESCE(SUM(PaidAmount), 0) AS TotalCollected,
                COALESCE(SUM(TotalFee - PaidAmount), 0) AS OutstandingFees,
                SUM(
                    CASE
                        WHEN PaidAmount < TotalFee
                         AND DueDate < CAST(GETDATE() AS DATE)
                        THEN 1 ELSE 0
                    END
                ) AS OverdueStudents
            FROM Students
        """)

        totals = cursor.fetchone()

        # 2. Student payment status distribution
        cursor.execute("""
            SELECT
                CASE
                    WHEN PaidAmount >= TotalFee THEN 'Paid'
                    WHEN DueDate < CAST(GETDATE() AS DATE) THEN 'Overdue'
                    WHEN PaidAmount > 0 THEN 'Partially Paid'
                    ELSE 'Pending'
                END AS FeeStatus,
                COUNT(*) AS StudentCount
            FROM Students
            GROUP BY
                CASE
                    WHEN PaidAmount >= TotalFee THEN 'Paid'
                    WHEN DueDate < CAST(GETDATE() AS DATE) THEN 'Overdue'
                    WHEN PaidAmount > 0 THEN 'Partially Paid'
                    ELSE 'Pending'
                END
        """)

        status_rows = cursor.fetchall()

        status_distribution = {
            "Paid": 0,
            "Partially Paid": 0,
            "Pending": 0,
            "Overdue": 0
        }

        for row in status_rows:
            status_distribution[row[0]] = row[1]

        response = {
            "success": True,
            "analytics": {
                "totalStudents": totals[0],
                "totalFeesCollected": float(totals[1]),
                "outstandingFees": float(totals[2]),
                "overdueStudents": int(totals[3] or 0),
                "paymentStatusDistribution": status_distribution
            }
        }

        logging.info("Business analytics retrieved successfully")

        return func.HttpResponse(
            json.dumps(response),
            status_code=200,
            mimetype="application/json"
        )

    except Exception:
        logging.exception("Business analytics retrieval failed")

        return func.HttpResponse(
            json.dumps({
                "success": False,
                "message": "Unable to retrieve business analytics"
            }),
            status_code=500,
            mimetype="application/json"
        )

    finally:
        if connection:
            connection.close()
