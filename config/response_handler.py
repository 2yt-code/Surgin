from rest_framework.response import Response
from rest_framework.exceptions import (
    APIException, 
    ErrorDetail, 
    ValidationError
)

class APIResponseHandler(Response):
    status_code = 200

    def __init__(
        self,
        detail=None,
        code=None,
        data=None,
        status=None,
    ):
        self.detail = detail or 'Successful response'
        self.code = code or None
        self.data = data if data else 'Successful'
        self.status_code = status if status else type(self).status_code

        response_data = dict(
            success=True,
            detail=self.detail,
            code=self.code,
            context=self.data,
            errors=None
        )
        super().__init__(
            data=None if self.status_code == 204 else response_data,
            status=self.status_code
        )

class APIExceptionHandler(APIException):
    status_code = 400
    default_code = 'api_error'

    def __init__(
        self,
        detail=None,
        code=None,
        errors=None,
        status=None,
    ):
        self.error_code = code or self.default_code
        self.errors = errors
        super().__init__(
            detail=detail or 'An error occurred',
            code=self.error_code,
        )
        if status is not None:
            self.status_code = status

    def get_response_data(self):
        error_detail = str(self.detail)
        errors = self.errors or {}

        return dict(
            success=False,
            detail=error_detail,
            code=self.error_code,
            context=None,
            errors=errors
        )

def normalize_validation_errors(errors):
    if isinstance(errors, ErrorDetail):
        return str(errors)
    
    if isinstance(errors, dict):
        return {
            key: normalize_validation_errors(value)
            for key, value in errors.items()
        }
    
    if isinstance(errors, (list, tuple)):
        return [normalize_validation_errors(value) for value in errors]
    return errors

def custom_exception_handler(exc, context):
    if isinstance(exc, APIExceptionHandler):
        return APIResponseHandler(
            detail=exc.detail,
            code=exc.error_code,
            status=exc.status_code,
            success=False,
            errors=exc.errors or {},
        )

    from rest_framework.views import exception_handler

    response = exception_handler(exc, context)
    if response is None:
        return None

    if isinstance(exc, ValidationError):
        return APIResponseHandler(
            detail='Validation failed',
            code='validation_error',
            status=response.status_code,
            success=False,
            errors=normalize_validation_errors(response.data),
        )

    response_data = response.data
    response_detail = (
        response_data.get('detail')
        if isinstance(response_data, dict)
        else None
    )
    detail = response_detail or getattr(
        exc,
        'default_detail',
        'An error occurred',
    )
    code = (
        response_data.get('code')
        if isinstance(response_data, dict)
        else None
    )
    code = (
        code
        or getattr(response_detail, 'code', None)
        or getattr(exc, 'default_code', 'error')
    )

    return APIResponseHandler(
        detail=str(detail),
        code=str(code),
        status=response.status_code,
        success=False,
    )