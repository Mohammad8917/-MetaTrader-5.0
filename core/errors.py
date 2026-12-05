"""Application exception hierarchy.

Responsibility: define typed errors shared by core and adapters.
Version: v1.00
Python: 3.13.17+
"""


class ApplicationError(Exception):
    """Base class for expected application failures."""


class MT5UnavailableError(ApplicationError):
    """Raised when the connected MT5 terminal cannot be reached."""


class MT5OperationError(ApplicationError):
    """Raised when an MT5 operation fails or returns invalid data."""


class DataValidationError(ApplicationError, ValueError):
    """Raised when broker data violates an internal data contract."""


class ConfigurationError(ApplicationError, ValueError):
    """Raised when application configuration is invalid."""
