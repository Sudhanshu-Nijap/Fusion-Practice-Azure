-- Display all student fee records
SELECT StudentID,
    Name,
    TotalFee,
    PaidAmount,
    (TotalFee - PaidAmount) AS RemainingFee,
    DueDate
FROM Students
ORDER BY StudentID;
-- Find students with pending fees
SELECT StudentID,
    Name,
    Email,
    TotalFee,
    PaidAmount,
    (TotalFee - PaidAmount) AS RemainingFee,
    DueDate
FROM Students
WHERE PaidAmount < TotalFee
ORDER BY StudentID;
-- Find overdue students
SELECT StudentID,
    Name,
    Email,
    TotalFee,
    PaidAmount,
    (TotalFee - PaidAmount) AS RemainingFee,
    DueDate
FROM Students
WHERE PaidAmount < TotalFee
    AND DueDate < CAST(GETDATE() AS DATE)
ORDER BY DueDate;