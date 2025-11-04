"""
Custom Exceptions for MetalRinok Application
"""


class MetalRinokException(Exception):
    """Base exception for MetalRinok application"""
    pass


class DatabaseConnectionError(MetalRinokException):
    """Raised when database connection fails"""
    pass


class DatabaseQueryError(MetalRinokException):
    """Raised when database query fails"""
    pass


class ConfigurationError(MetalRinokException):
    """Raised when configuration is invalid"""
    pass


class ValidationError(MetalRinokException):
    """Raised when input validation fails"""
    pass

