from __future__ import annotations


class PharmcowError(Exception):
    """Domain error with a stable code and an HTTP status for the API layer."""

    def __init__(self, code: str, message: str, http_status: int = 400) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.http_status = http_status
