CREATE
OR ALTER VIEW vw_StudentFeeDetails AS
SELECT StudentID,
    Name,
    Email,
    Course,
    TotalFee,
    PaidAmount,
    (TotalFee - PaidAmount) AS RemainingFee,
    DueDate,
    EntraObjectID,
    CASE
        WHEN PaidAmount >= TotalFee THEN 'Paid'
        WHEN DueDate < CAST(GETDATE() AS DATE) THEN 'Overdue'
        ELSE 'Pending'
    END AS FeeStatus
FROM Students;