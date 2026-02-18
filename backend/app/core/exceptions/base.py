from typing import Any, Dict , Optional
from fastapi import status

class BaseAppException(Exception):
    """
    The Base Class for all FARE custom errors.
    
    Attributes:
    status_code(int): HTTP status (400,404,500)
    message (str): Human readable error message.
    error_code (str): Machine-readable code (eg., "IMG_FORMAT_ERROR")
    details (dict): Optional extra data (e.g., which field failed)
    """

    def __init__(
        self,
        status_code: int,
        message: str,
        error_code:str = "GENERIC_ERROR",
        details: Optional[Dict[str,Any]] = None,
        ):

        super().__init__(message)
        self.status_code = status_code
        self.message = message
        self.error_code = error_code
        self.details = details or {}


    # domain Specific errors

class InvalidImageFormatException(BaseAppException):
    def __init__(self,file_type:str, allowed_types:list):
        super().__init__(
            status_code = status.HTTP_400_BAD_REQUEST,
            message = f"Invalid file format: {file_type}",
            error_code = "INVALID_IMAGE_FORMAT",
            details= {"received":file_type, "allowed": allowed_types}
        )

class AIProcessingException(BaseAppException):
    """ Raised when the gemini API fails or returns garbage."""
    def __init__(self,details:str):
        super().__init__(
            status_code = status.HTTP_502_BAD_GATEWAY,
            message = "AI Service is currently unavailable",
            error_code = "AI_SERVICE_FAILURE",
            details= {"upstream_error": details}
        )

class ResourceNotFoundException(BaseAppException):
    """ Raised when querying a DB item that doesn't exists."""
    def __init__(self,resource:str,resource_id:str):
        super().__init__(
            status_code = status.HTTP_404_NOT_FOUND,
            message= f"{resource} not found",
            error_code = "RESOURCE_NOT_FOUND",
            details = {'resource': resource, 'id': resource_id}
        )