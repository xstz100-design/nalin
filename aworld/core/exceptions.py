# coding: utf-8
# Copyright (c) 2025 inclusionAI.
import traceback
from typing import Optional, Dict, Any


class AWorldRuntimeException(Exception):
    """Base exception class for AWorld runtime errors.
    
    This exception should be raised when runtime-specific errors occur
    within the AWorld framework.
    
    Attributes:
        message: Human-readable error message describing what went wrong.
        context: Additional context information about the error.
        original_exception: The original exception if this is a wrapper.
    """

    def __init__(
        self,
        message: str,
        context: Optional[Dict[str, Any]] = None,
        original_exception: Optional[Exception] = None,
    ) -> None:
        """Initialize the AWorld runtime exception.
        
        Args:
            message: Descriptive error message.
            context: Additional context information (optional).
            original_exception: Original exception being wrapped (optional).
        """
        self.message = message
        self.context = context or {}
        self.original_exception = original_exception
        super().__init__(self.message)

    def __str__(self) -> str:
        """Return string representation of the exception."""
        error_str = f"{self.__class__.__name__}: {self.message}"
        if self.context:
            context_str = ", ".join(f"{k}={v}" for k, v in self.context.items())
            error_str += f" [{context_str}]"
        if self.original_exception:
            error_str += f" (caused by: {type(self.original_exception).__name__}: {str(self.original_exception)})"
        return error_str

    def __repr__(self) -> str:
        """Return detailed representation."""
        return f"{self.__class__.__name__}(message={self.message!r}, context={self.context!r})"

    def add_context(self, key: str, value: Any) -> "AWorldRuntimeException":
        """Add context information to the exception.
        
        Args:
            key: Context key.
            value: Context value.
            
        Returns:
            Self for method chaining.
        """
        self.context[key] = value
        return self

    def get_traceback_info(self) -> str:
        """Get formatted traceback information."""
        if self.original_exception:
            return "".join(traceback.format_exception(
                type(self.original_exception),
                self.original_exception,
                self.original_exception.__traceback__,
            ))
        return traceback.format_exc()


class AWorldConfigurationError(AWorldRuntimeException):
    """Exception raised for configuration-related errors."""
    pass


class AWorldConnectionError(AWorldRuntimeException):
    """Exception raised for connection and network-related errors."""
    pass


class AWorldToolExecutionError(AWorldRuntimeException):
    """Exception raised when tool execution fails."""
    pass


class AWorldTimeoutError(AWorldRuntimeException):
    """Exception raised when operation times out."""
    pass


class AWorldValidationError(AWorldRuntimeException):
    """Exception raised for validation failures."""
    pass


class AWorldMemoryError(AWorldRuntimeException):
    """Exception raised for memory management issues."""
    pass


class AWorldModelError(AWorldRuntimeException):
    """Exception raised for model-related errors."""
    pass


class AWorldAgentError(AWorldRuntimeException):
    """Exception raised for agent-related errors."""
    pass


class AWorldTaskError(AWorldRuntimeException):
    """Exception raised for task execution errors."""
    pass


def safe_exception_handler(func):
    """Decorator to safely handle exceptions with logging.
    
    Args:
        func: Function to wrap.
        
    Returns:
        Wrapped function with exception handling.
    """
    from functools import wraps
    
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except AWorldRuntimeException:
            # Re-raise AWorld exceptions as-is
            raise
        except Exception as e:
            # Wrap unexpected exceptions
            error_msg = f"Unexpected error in {func.__name__}: {str(e)}"
            raise AWorldRuntimeException(
                message=error_msg,
                context={"function": func.__name__, "args_count": len(args)},
                original_exception=e,
            ) from e
    
    return wrapper
