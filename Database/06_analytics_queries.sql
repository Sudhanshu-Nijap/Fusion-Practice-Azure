-- Total students
SELECT COUNT(*) AS TotalStudents
FROM Students;
-- Total fees assessed
SELECT SUM(TotalFee) AS TotalFees
FROM Students;
-- Total fees collected
SELECT SUM(PaidAmount) AS FeesCollected
FROM Students;
-- Total outstanding fees
SELECT SUM(TotalFee - PaidAmount) AS OutstandingFees
FROM Students;
-- Number of overdue students
SELECT COUNT(*) AS OverdueStudents
FROM Students
WHERE PaidAmount < TotalFee
    AND DueDate < CAST(GETDATE() AS DATE);