import os
import sqlite3
import json
from pathlib import Path
from dotenv import load_dotenv
import psycopg


BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")
DATA_DIR = BASE_DIR / "data"
DATABASE_PATH = DATA_DIR / "loan_management.db"

DATABASE_URL = os.getenv("DATABASE_URL")

class PostgresCursor:
    def __init__(self, cursor):
        self.cursor = cursor

    def execute(self, query, params=None):
        query = query.replace("?", "%s")

        if params is None:
            return self.cursor.execute(query)

        return self.cursor.execute(query, params)

    def fetchone(self):
        return self.cursor.fetchone()

    def fetchall(self):
        return self.cursor.fetchall()

    @property
    def description(self):
        return self.cursor.description

    @property
    def rowcount(self):
        return self.cursor.rowcount

    def close(self):
        self.cursor.close()


class PostgresConnection:
    def __init__(self, connection):
        self.connection = connection

    def cursor(self):
        return PostgresCursor(self.connection.cursor())

    def commit(self):
        self.connection.commit()

    def rollback(self):
        self.connection.rollback()

    def close(self):
        self.connection.close()

def is_postgres():
    return bool(DATABASE_URL)


def get_connection():
    if is_postgres():
        connection = psycopg.connect(DATABASE_URL)
        return PostgresConnection(connection)

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(str(DATABASE_PATH))
    connection.execute("PRAGMA foreign_keys = ON")

    return connection

def auto_id_primary_key():
    if is_postgres():
        return "BIGSERIAL PRIMARY KEY"

    return "INTEGER PRIMARY KEY AUTOINCREMENT"

def create_table():
    connection = get_connection()
    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS loan_applications (
                customer_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                age INTEGER,
                monthly_income REAL,
                monthly_expenses REAL,
                existing_emi REAL,
                loan_amount REAL,
                loan_tenure_months INTEGER,
                annual_interest_rate REAL
            )
        """)

        connection.commit()
    finally:
        connection.close()



def insert_application(applicant):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO loan_applications (
                customer_id,
                name,
                age,
                monthly_income,
                monthly_expenses,
                existing_emi,
                loan_amount,
                loan_tenure_months,
                annual_interest_rate,
                owner_user_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                applicant["customer_id"],
                applicant["name"],
                applicant["age"],
                applicant["monthly_income"],
                applicant["monthly_expenses"],
                applicant["existing_emi"],
                applicant["loan_amount"],
                applicant["loan_tenure_months"],
                applicant["annual_interest_rate"],
                applicant["owner_user_id"]
            )
        )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_all_applications():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("SELECT * FROM loan_applications")

        columns = [description[0] for description in cursor.description]

        rows = cursor.fetchall()

        applications = [
            dict(zip(columns, row))
            for row in rows
        ]

        return applications

    finally:
        connection.close()





def get_application_by_customer_id(customer_id):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM loan_applications WHERE customer_id = ?",
            (customer_id,)
        )

        row = cursor.fetchone()

        if row is None:
            return None

        columns = [
            description[0]
            for description in cursor.description
        ]

        return dict(zip(columns, row))

    finally:
        connection.close()



def delete_application(customer_id):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "DELETE FROM loan_applications WHERE customer_id = ?",
            (customer_id,)
        )
        connection.commit()
        return cursor.rowcount
    finally:
        connection.close()

def update_application(customer_id, updates):

    allowed_fields = {
        "name",
        "age",
        "monthly_income",
        "monthly_expenses",
        "existing_emi",
        "loan_amount",
        "loan_tenure_months",
        "annual_interest_rate"
    }

    if not updates:
        raise ValueError("No updates provided")

    for field in updates:
        if field not in allowed_fields:
            raise ValueError(f"Invalid field: {field}")

    set_clause = ", ".join(
        f"{field} = ?" for field in updates
    )

    values = list(updates.values())
    values.append(customer_id)

    connection = get_connection()

    try:
        cursor = connection.cursor()

        query = f"""
            UPDATE loan_applications
            SET {set_clause}
            WHERE customer_id = ?
        """

        cursor.execute(query, values)
        connection.commit()

        return cursor.rowcount

    finally:
        connection.close()

def migrate_database():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        if is_postgres():
            cursor.execute("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_schema = current_schema()
                AND table_name = 'loan_applications'
            """)

            existing_columns = {
                column[0] for column in cursor.fetchall()
            }

        else:
            cursor.execute("PRAGMA table_info(loan_applications)")

            existing_columns = {
                column[1] for column in cursor.fetchall()
            }

        if "application_status" not in existing_columns:
            cursor.execute("""
                ALTER TABLE loan_applications
                ADD COLUMN application_status TEXT
                NOT NULL DEFAULT 'SUBMITTED'
            """)

        if "created_at" not in existing_columns:
            cursor.execute("""
                ALTER TABLE loan_applications
                ADD COLUMN created_at TEXT
            """)

        if "updated_at" not in existing_columns:
            cursor.execute("""
                ALTER TABLE loan_applications
                ADD COLUMN updated_at TEXT
            """)

        if "owner_user_id" not in existing_columns:
            cursor.execute("""
                ALTER TABLE loan_applications
                ADD COLUMN owner_user_id TEXT
            """)

        cursor.execute("""
            UPDATE loan_applications
            SET created_at = CURRENT_TIMESTAMP
            WHERE created_at IS NULL
        """)

        cursor.execute("""
            UPDATE loan_applications
            SET updated_at = CURRENT_TIMESTAMP
            WHERE updated_at IS NULL
        """)

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

        


def update_application_status(
    customer_id,
    new_status,
    changed_by,
    reason=None
):

    allowed_transitions = {
        "SUBMITTED": ["DOCUMENT_REVIEW"],
        "DOCUMENT_REVIEW": ["ELIGIBILITY_REVIEW"],
        "ELIGIBILITY_REVIEW": ["PENDING_HUMAN_REVIEW"],
        "PENDING_HUMAN_REVIEW": ["APPROVED", "REJECTED"],
        "APPROVED": [],
        "REJECTED": []
    }

    valid_statuses = {
        status
        for statuses in allowed_transitions.values()
        for status in statuses
    } | {"SUBMITTED"}

    if new_status not in valid_statuses:
        raise ValueError("Invalid application status")

    if not isinstance(changed_by, str) or not changed_by.strip():
        raise ValueError("changed_by is required")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT application_status
            FROM loan_applications
            WHERE customer_id = ?
        """, (customer_id,))

        row = cursor.fetchone()

        if row is None:
            return False

        old_status = row[0]

        if new_status not in allowed_transitions[old_status]:
            raise ValueError(
                f"Cannot change status from {old_status} to {new_status}"
            )

        cursor.execute("""
            UPDATE loan_applications
            SET application_status = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE customer_id = ?
        """, (new_status, customer_id))

        cursor.execute("""
            INSERT INTO application_status_history (
                customer_id,
                old_status,
                new_status,
                changed_by,
                reason
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            customer_id,
            old_status,
            new_status,
            changed_by,
            reason
        ))

        connection.commit()

        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def create_status_history_table():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS application_status_history (
                id {auto_id_primary_key()},
                customer_id TEXT NOT NULL,
                old_status TEXT,
                new_status TEXT NOT NULL,
                changed_by TEXT NOT NULL,
                reason TEXT,
                changed_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id)
                    REFERENCES loan_applications(customer_id)
            )
        """)

        connection.commit()

    finally:
        connection.close()

def get_application_status_history(customer_id):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("""
SELECT
    old_status,
    new_status,
    changed_by,
    reason,
    changed_at
FROM application_status_history
WHERE customer_id = ?
ORDER BY id ASC
""", (customer_id,))
        rows = cursor.fetchall()
        columns = [
            description[0]
            for description in cursor.description
        ]
        return [
            dict(zip(columns, row))
            for row in rows
        ]
    finally:
        connection.close()


def update_application_status_db(
    customer_id,
    new_status,
    changed_by,
    reason=None
):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT application_status
            FROM loan_applications
            WHERE customer_id = ?
        """, (customer_id,))

        row = cursor.fetchone()

        if row is None:
            return False

        old_status = row[0]

        cursor.execute("""
            UPDATE loan_applications
            SET application_status = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE customer_id = ?
        """, (new_status, customer_id))

        cursor.execute("""
            INSERT INTO application_status_history (
                customer_id, old_status, new_status,
                changed_by, reason
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            customer_id,
            old_status,
            new_status,
            changed_by,
            reason
        ))

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

def get_application_status_history_db(customer_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT old_status, new_status, changed_by,
                   reason, changed_at
            FROM application_status_history
            WHERE customer_id = ?
            ORDER BY id ASC
        """, (customer_id,))

        rows = cursor.fetchall()

        columns = [
            description[0]
            for description in cursor.description
        ]

        return [
            dict(zip(columns, row))
            for row in rows
        ]

    finally:
        connection.close()


def create_users_table():
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id TEXT PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL
)
""")
        connection.commit()
    finally:
        connection.close()


def create_document_reviews_table():
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS document_reviews (
                review_id {auto_id_primary_key()},
                customer_id TEXT NOT NULL,
                file_name TEXT NOT NULL,
                document_type TEXT NOT NULL,

                extracted_data TEXT NOT NULL,
                validation_data TEXT,
                discrepancy_data TEXT,

                review_status TEXT NOT NULL DEFAULT 'PENDING'
                    CHECK (
                        review_status IN (
                            'PENDING',
                            'REVIEWED',
                            'NEEDS_CORRECTION'
                        )
                    ),

                reviewer_id TEXT,
                reviewer_comment TEXT,

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                reviewed_at TIMESTAMP,

                FOREIGN KEY (customer_id)
                    REFERENCES loan_applications(customer_id)
            )
        """)

        conn.commit()

    finally:
        conn.close()


def create_ml_prediction_history_table():

    conn = get_connection()

    try:

        cursor = conn.cursor()

        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS ml_prediction_history (
                prediction_id {auto_id_primary_key()},
                customer_id TEXT NOT NULL,

                officer_id TEXT NOT NULL,

                model_version TEXT NOT NULL,

                input_data TEXT NOT NULL,

                predicted_class INTEGER NOT NULL,

                default_probability REAL NOT NULL,

                model_signal TEXT NOT NULL,

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()

    finally:

        conn.close()


def create_user_db(user):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            """
INSERT INTO USERS(
    user_id,
    username,
    password_hash,
    role
)
VALUES(?, ?, ?, ?)
""",
(
    user["user_id"],
    user["username"],
    user["password_hash"],
    user["role"]
)
        )
        connection.commit()
    finally:
        connection.close()

def get_user_by_username_db(username):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        )
        row = cursor.fetchone()

        if row is None:
            return None
        columns = [
            description[0]
            for description in cursor.description
        ]
        return dict(zip(columns, row))
    finally:
        connection.close()

def get_user_by_id_db(user_id):
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT * FROM users WHERE user_id = ?",
            (user_id,)
        )
        row = cursor.fetchone()
        if row is None:
            return None
        columns = [
            description[0]
            for description in cursor.description
        ]
        return dict(zip(columns, row))
    finally:
        connection.close()

def save_document_review_db(
    customer_id,
    file_name,
    document_type,
    extracted_data,
    validation_data=None,
    discrepancy_data=None
):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        query = """
            INSERT INTO document_reviews (
                customer_id,
                file_name,
                document_type,
                extracted_data,
                validation_data,
                discrepancy_data
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """

        if is_postgres():
            query += " RETURNING review_id"

        cursor.execute(query, (
            customer_id,
            file_name,
            document_type,
            json.dumps(extracted_data),
            json.dumps(validation_data),
            json.dumps(discrepancy_data)
        ))

        if is_postgres():
            review_id = cursor.fetchone()[0]
        else:
            review_id = cursor.lastrowid

        conn.commit()

        return review_id

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

def get_document_review_db(review_id):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT *
            FROM document_reviews
            WHERE review_id = ?
        """, (review_id,))

        row = cursor.fetchone()

        if row is None:
            return None

        columns = [column[0] for column in cursor.description]
        result = dict(zip(columns, row))

        result["extracted_data"] = json.loads(
            result["extracted_data"]
        )

        result["validation_data"] = (
            json.loads(result["validation_data"])
            if result["validation_data"]
            else None
        )

        result["discrepancy_data"] = (
            json.loads(result["discrepancy_data"])
            if result["discrepancy_data"]
            else None
        )

        return result

    finally:
        conn.close()


def update_document_review_db(
    review_id,
    reviewer_id,
    review_status,
    reviewer_comment
):
    allowed_statuses = {
        "REVIEWED",
        "NEEDS_CORRECTION"
    }

    if review_status not in allowed_statuses:
        raise ValueError("Invalid document review status.")

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE document_reviews
            SET
                review_status = ?,
                reviewer_id = ?,
                reviewer_comment = ?,
                reviewed_at = CURRENT_TIMESTAMP
            WHERE review_id = ?
        """, (
            review_status,
            reviewer_id,
            reviewer_comment,
            review_id
        ))

        conn.commit()

        return cursor.rowcount > 0

    finally:
        conn.close()

def get_pending_document_reviews_db():
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT *
            FROM document_reviews
            WHERE review_status = 'PENDING'
            ORDER BY created_at ASC
        """)

        rows = cursor.fetchall()

        columns = [
            column[0]
            for column in cursor.description
        ]

        results = []

        for row in rows:
            review = dict(zip(columns, row))

            review["extracted_data"] = json.loads(
                review["extracted_data"]
            )

            review["validation_data"] = (
                json.loads(review["validation_data"])
                if review["validation_data"]
                else None
            )

            review["discrepancy_data"] = (
                json.loads(review["discrepancy_data"])
                if review["discrepancy_data"]
                else None
            )

            results.append(review)

        return results

    finally:
        conn.close()


def save_ml_prediction_db(
    customer_id,
    officer_id,
    model_version,
    input_data,
    predicted_class,
    default_probability,
    model_signal
):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        query = """
            INSERT INTO ml_prediction_history (
                customer_id,
                officer_id,
                model_version,
                input_data,
                predicted_class,
                default_probability,
                model_signal
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """

        if is_postgres():
            query += " RETURNING prediction_id"

        cursor.execute(query, (
            customer_id,
            officer_id,
            model_version,
            json.dumps(input_data),
            predicted_class,
            default_probability,
            model_signal
        ))

        if is_postgres():
            prediction_id = cursor.fetchone()[0]
        else:
            prediction_id = cursor.lastrowid

        conn.commit()

        return prediction_id

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def get_ml_prediction_history_db(customer_id):

    conn = get_connection()

    try:

        cursor = conn.cursor()

        cursor.execute("""
            SELECT *
            FROM ml_prediction_history
            WHERE customer_id = ?
            ORDER BY created_at DESC, prediction_id DESC
        """, (customer_id,))

        rows = cursor.fetchall()

        columns = [
            description[0]
            for description in cursor.description
        ]

        results = []

        for row in rows:

            record = dict(zip(columns, row))

            record["input_data"] = json.loads(
                record["input_data"]
            )

            results.append(record)

        return results

    finally:

        conn.close()
