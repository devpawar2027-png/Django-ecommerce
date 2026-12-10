import pymysql
from django.db.backends.base.base import BaseDatabaseWrapper
from django.db.backends.mysql.features import DatabaseFeatures

# PyMySQL initialization
pymysql.install_as_MySQLdb()

# Compatibility patches for MariaDB 10.4.x (standard XAMPP)
BaseDatabaseWrapper.check_database_version_supported = lambda self: None
DatabaseFeatures.can_return_columns_from_insert = property(lambda self: False)
