"""
================================================================================
db_helper.py
Purpose: Database connection and Stored Procedure execution
Security: Only executes Stored Procedures, no direct SQL queries
================================================================================
"""

import pyodbc
from typing import Optional, List, Dict, Any
import traceback


class DatabaseHelper:
    """
    Class for database connection and executing Stored Procedures only.
    Handles errors gracefully and returns structured results.
    """

    # ⚠️ IMPORTANT: Update Connection String here
    CONNECTION_STRING = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=.;"  # ← Change to your server name
        "DATABASE=SecurRMS;"
        "Trusted_Connection=yes;"
    )

    @staticmethod
    def get_connection():
        """
        Create a database connection.
        Raises Exception if connection fails.
        """
        try:
            return pyodbc.connect(DatabaseHelper.CONNECTION_STRING)
        except pyodbc.Error as e:
            raise Exception(f"Database connection failed: {str(e)}")
        except Exception as e:
            raise Exception(f"Unexpected error connecting to database: {str(e)}")

    @staticmethod
    def execute_sp(
        procedure_name: str, parameters: Optional[List[tuple]] = None
    ) -> List[Dict[str, Any]]:
        """
        Execute a Stored Procedure and return results as a list of dictionaries.

        Args:
            procedure_name: Name of the stored procedure (e.g., 'usp_Login')
            parameters: Optional list of tuples (param_name, param_value)

        Returns:
            List of dictionaries where each dict represents a row

        Raises:
            Exception: If execution fails or returns an error message
        """
        conn = None
        cursor = None

        try:
            conn = DatabaseHelper.get_connection()
            cursor = conn.cursor()

            # Build parameter placeholders for EXEC statement
            if parameters:
                # Extract parameter names and values
                param_names = [param[0] for param in parameters]
                param_values = [param[1] for param in parameters]

                # Build EXEC statement with named parameters
                param_str = ", ".join([f"{name}=?" for name in param_names])
                query = f"EXEC {procedure_name} {param_str}"

                cursor.execute(query, param_values)
            else:
                # No parameters
                query = f"EXEC {procedure_name}"
                cursor.execute(query)

            # Get column names
            columns = (
                [column[0] for column in cursor.description]
                if cursor.description
                else []
            )

            # Fetch all results
            results = []
            rows = cursor.fetchall()

            for row in rows:
                row_dict = {}
                for i, col_name in enumerate(columns):
                    # Handle None values and convert to appropriate Python types
                    value = row[i]
                    if value is None:
                        row_dict[col_name] = None
                    else:
                        row_dict[col_name] = value
                results.append(row_dict)

            # Commit transaction
            conn.commit()

            # Check for error messages in results
            if results and len(results) > 0:
                first_row = results[0]
                if "ErrorMessage" in first_row and first_row["ErrorMessage"]:
                    error_msg = first_row["ErrorMessage"]
                    raise Exception(error_msg)

            return results

        except pyodbc.Error as e:
            if conn:
                conn.rollback()
            error_msg = f"Database error executing {procedure_name}: {str(e)}"
            raise Exception(error_msg)
        except Exception as e:
            if conn:
                conn.rollback()
            # Re-raise if it's already our formatted exception
            if "Database error" in str(e) or "ErrorMessage" in str(e):
                raise
            error_msg = f"Error executing {procedure_name}: {str(e)}"
            raise Exception(error_msg)
        finally:
            # Clean up resources
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    @staticmethod
    def test_connection() -> bool:
        """
        Test database connection.
        Returns True if successful, False otherwise.
        """
        try:
            conn = DatabaseHelper.get_connection()
            conn.close()
            return True
        except Exception:
            return False
