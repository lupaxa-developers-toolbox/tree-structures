"""A segment tree for range sums, minimums, and maximums."""

from __future__ import annotations

from collections.abc import Sequence


class SegmentTree:
    """A range tree over a fixed list of numbers.

    ``operation`` is ``sum``, ``min``, or ``max``. ``query`` uses a half-open range, like a slice.
    """

    def __init__(self, values: Sequence[float], *, operation: str = "sum") -> None:
        if operation not in {"sum", "min", "max"}:
            raise ValueError("Operation must be sum, min, or max.")
        if len(values) == 0:
            raise ValueError("A segment tree needs at least one value.")
        self.operation = operation
        self._count = len(values)
        size = 1
        while size < self._count:
            size *= 2
        self._size = size
        if operation == "sum":
            identity = 0.0
        elif operation == "min":
            identity = float("inf")
        else:
            identity = float("-inf")
        self._identity = identity
        self._tree = [identity] * (2 * size)
        for index, value in enumerate(values):
            self._tree[size + index] = float(value)
        for index in range(size - 1, 0, -1):
            self._tree[index] = self._combine(self._tree[index * 2], self._tree[index * 2 + 1])

    def __len__(self) -> int:
        return self._count

    def update(self, index: int, value: float) -> None:
        """Replace the value at ``index``."""
        if index < 0 or index >= self._count:
            raise IndexError(f"Index {index} is outside the tree.")
        cursor = self._size + index
        self._tree[cursor] = float(value)
        cursor //= 2
        while cursor:
            self._tree[cursor] = self._combine(self._tree[cursor * 2], self._tree[cursor * 2 + 1])
            cursor //= 2

    def query(self, start: int, end: int) -> float:
        """Return the combination of the half-open range ``start:end``."""
        if start < 0 or end > self._count or start >= end:
            raise IndexError(f"Range {start}:{end} is outside the tree.")
        return self._query(1, 0, self._size, start, end)

    def _query(self, index: int, left: int, right: int, start: int, end: int) -> float:
        if start <= left and right <= end:
            return self._tree[index]
        if right <= start or end <= left:
            return self._identity
        middle = (left + right) // 2
        return self._combine(
            self._query(index * 2, left, middle, start, end),
            self._query(index * 2 + 1, middle, right, start, end),
        )

    def _combine(self, left: float, right: float) -> float:
        if self.operation == "sum":
            return left + right
        if self.operation == "min":
            return left if left < right else right
        return left if left > right else right
