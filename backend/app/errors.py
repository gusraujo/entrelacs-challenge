class NotFound(Exception):
    """The record does not exist, or it belongs to someone else. Callers cannot tell the two apart."""


class AlreadySubmitted(Exception):
    """A submitted check-in is final and cannot be changed or submitted again."""
