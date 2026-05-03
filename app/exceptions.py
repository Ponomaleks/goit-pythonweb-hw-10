"""Application-specific exceptions."""


class ApplicationError(Exception):
    """Base class for all application exceptions."""

    pass


class ContactNotFoundError(ApplicationError):
    """Raised when a contact cannot be found."""

    pass


class ContactAlreadyExistsError(ApplicationError):
    """Raised when attempting to create a contact with a duplicate email."""

    pass


class ValidationError(ApplicationError):
    """Raised when a request contains invalid data."""

    pass
