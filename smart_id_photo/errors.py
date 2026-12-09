"""Shared application exceptions."""


class MissingModelError(RuntimeError):
    """Raised when a required model file has not been downloaded yet."""
