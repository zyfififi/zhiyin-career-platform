"""Backward-compatible import path for the MySQL production manager.

The module name is retained because the repository layer historically imports
``pg_manager`` from here. The object itself is no longer a PostgreSQL manager:
it accepts only ``MYSQL_URL`` and uses the MySQL implementation.
"""

from yuxi.storage.mysql.manager import MySQLManager, mysql_manager

PostgresManager = MySQLManager
pg_manager = mysql_manager

__all__ = ["MySQLManager", "PostgresManager", "pg_manager"]
