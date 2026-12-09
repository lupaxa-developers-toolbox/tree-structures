"""Errors raised by a search tree."""

from __future__ import annotations


class EmptyTreeError(Exception):
    """The tree has no keys."""


class DuplicateKeyError(Exception):
    """The key is already stored."""


class KeyNotFoundError(KeyError):
    """The key is not stored.

    This is a ``KeyError``. ``str(error)`` is the message without an extra pair of quotes.
    """

    def __str__(self) -> str:
        if len(self.args) == 1 and isinstance(self.args[0], str):
            return self.args[0]
        return Exception.__str__(self)
