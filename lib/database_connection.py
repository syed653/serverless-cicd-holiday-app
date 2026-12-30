import os

import psycopg
from flask import g
from psycopg.rows import dict_row


# This class wraps psycopg and provides a small interface for repositories.
class DatabaseConnection:
    DEV_DATABASE_NAME = "holiday-booking"
    TEST_DATABASE_NAME = "holiday-booking-test"

    def __init__(self, test_mode=False):
        self.connection = None
        self.test_mode = test_mode

    def connect(self):
        try:
            self.connection = psycopg.connect(
                f"postgresql:///{self._database_name()}",
                row_factory=dict_row,
            )
        except psycopg.OperationalError as error:
            database_name = self._database_name()
            raise Exception(
                f"Couldn't connect to the database {database_name}! "
                f"Did you create it using `createdb '{database_name}'`?"
            ) from error
        return self.connection

    def seed(self, sql_filename):
        self._check_connection()
        if not os.path.exists(sql_filename):
            raise Exception(f"File {sql_filename} does not exist")
        with open(sql_filename, "r", encoding="utf-8") as sql_file:
            with self.connection.cursor() as cursor:
                cursor.execute(sql_file.read())
        self.connection.commit()

    def execute(self, query, params=()):
        self._check_connection()
        with self.connection.cursor() as cursor:
            cursor.execute(query, params)
            if cursor.description is not None:
                result = cursor.fetchall()
            else:
                result = None
            self.connection.commit()
            return result

    CONNECTION_MESSAGE = (
        "DatabaseConnection.execute: Cannot run a SQL query because the "
        "connection has not been opened. Call DatabaseConnection.connect() "
        "first in app.py or in your tests."
    )

    def _check_connection(self):
        if self.connection is None:
            raise Exception(self.CONNECTION_MESSAGE)

    def _database_name(self):
        return self.TEST_DATABASE_NAME if self.test_mode else self.DEV_DATABASE_NAME


def get_flask_database_connection(app):
    if not hasattr(g, "flask_database_connection"):
        test_mode = os.getenv("APP_ENV") == "test" or app.config.get("TESTING", False)
        g.flask_database_connection = DatabaseConnection(test_mode=test_mode)
        g.flask_database_connection.connect()
    return g.flask_database_connection
