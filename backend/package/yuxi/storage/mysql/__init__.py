"""MySQL-backed persistence used by the production Zhiyin deployment."""

from .manager import MySQLManager, mysql_manager

__all__ = ["MySQLManager", "mysql_manager"]
