CREATE USER [func-fee-management-api]
FROM EXTERNAL PROVIDER;
ALTER ROLE db_datareader
ADD MEMBER [func-fee-management-api];
ALTER ROLE db_datawriter
ADD MEMBER [func-fee-management-api];