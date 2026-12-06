import struct
import pyodbc

from azure.identity import DefaultAzureCredential

SERVER = "sqlserver-fee-management.database.windows.net"
DATABASE = "sqldb-fee-management"

SQL_COPT_SS_ACCESS_TOKEN = 1256


def get_connection():

    credential = DefaultAzureCredential()

    token = credential.get_token(
        "https://database.windows.net/.default"
    ).token

    token_bytes = token.encode("utf-16-le")

    token_struct = struct.pack(
        "<I", len(token_bytes)
    ) + token_bytes

    connection_string = (
        "DRIVER={ODBC Driver 18 for SQL Server};"
        f"SERVER=tcp:{SERVER},1433;"
        f"DATABASE={DATABASE};"
        "Encrypt=yes;"
        "TrustServerCertificate=no;"
        "Connection Timeout=30;"
    )

    connection = pyodbc.connect(
        connection_string,
        attrs_before={
            SQL_COPT_SS_ACCESS_TOKEN: token_struct
        }
    )

    return connection
