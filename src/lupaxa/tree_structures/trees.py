"""Binary search tree and AVL tree."""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from functools import total_ordering
from typing import Generic, Protocol, TypeVar, cast

from lupaxa.tree_structures.exceptions import DuplicateKeyError, EmptyTreeError, KeyNotFoundError

_MISSING = object()


@total_ordering
class SupportsLessThan(Protocol):
    """A value that can be ordered with ``<``."""

    def __lt__(self, other: object) -> bool:
        """Return whether this value is ordered before ``other``."""
        raise NotImplementedError


KeyT = TypeVar("KeyT", bound=SupportsLessThan)
ValueT = TypeVar("ValueT")


class _Node(Generic[KeyT, ValueT]):
    __slots__ = ("color", "has_value", "height", "key", "left", "parent", "right", "value")

    def __init__(self, key: KeyT, value: ValueT, *, has_value: bool) -> None:
        self.key = key
        self.value = value
        self.has_value = has_value
        self.left: _Node[KeyT, ValueT] | None = None
        self.right: _Node[KeyT, ValueT] | None = None
        self.parent: _Node[KeyT, ValueT] | None = None
        self.height = 1
        self.color = "black"


def _height(node: _Node[KeyT, ValueT] | None) -> int:
    return 0 if node is None else node.height


def _update(node: _Node[KeyT, ValueT]) -> None:
    node.height = 1 + max(_height(node.left), _height(node.right))


def _balance(node: _Node[KeyT, ValueT]) -> int:
    return _height(node.left) - _height(node.right)


def _rotate_left(node: _Node[KeyT, ValueT]) -> _Node[KeyT, ValueT]:
    child = node.right
    assert child is not None
    node.right = child.left
    child.left = node
    _update(node)
    _update(child)
    return child


def _rotate_right(node: _Node[KeyT, ValueT]) -> _Node[KeyT, ValueT]:
    child = node.left
    assert child is not None
    node.left = child.right
    child.right = node
    _update(node)
    _update(child)
    return child


def _equal(left: KeyT, right: KeyT) -> bool:
    return not left < right and not right < left


class BinarySearchTree(Generic[KeyT, ValueT]):
    """A binary search tree. Keys come out in sorted order.

    Passing only a key stores that key as its value. Passing a value stores the pair.
    """

    def __init__(self, keys: Iterable[KeyT] | None = None) -> None:
        self._root: _Node[KeyT, ValueT] | None = None
        self._size = 0
        if keys is not None:
            for key in keys:
                self.insert(key)

    def __len__(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[KeyT]:
        yield from self._inorder(self._root)

    def __contains__(self, key: object) -> bool:
        try:
            return self._find(cast(KeyT, key)) is not None
        except TypeError:
            return False

    def insert(self, key: KeyT, value: ValueT | object = _MISSING) -> None:
        """Store ``key``. A second argument stores that value. A repeated key raises ``DuplicateKeyError``."""
        stored: ValueT
        stored, has_value = _stored_value(key, value)
        self._root = self._insert(self._root, key, stored, has_value)

    def delete(self, key: KeyT) -> None:
        """Remove ``key``. A missing key raises ``KeyNotFoundError``."""
        self._root = self._delete(self._root, key)

    def lookup(self, key: KeyT) -> ValueT:
        """Return the value stored for ``key``."""
        node = self._find(key)
        if node is None:
            raise KeyNotFoundError(f"Key {key!r} was not found.")
        return node.value

    def items(self) -> Iterator[tuple[KeyT, ValueT]]:
        """Yield each key and its value in sorted order."""
        yield from self._items(self._root)

    def minimum(self) -> KeyT:
        """Return the smallest key."""
        if self._root is None:
            raise EmptyTreeError("The tree is empty.")
        return self._minimum_node(self._root).key

    def maximum(self) -> KeyT:
        """Return the largest key."""
        if self._root is None:
            raise EmptyTreeError("The tree is empty.")
        return self._maximum_node(self._root).key

    def successor(self, key: KeyT) -> KeyT:
        """Return the next stored key above ``key``."""
        return self._neighbour(key, above=True)

    def predecessor(self, key: KeyT) -> KeyT:
        """Return the next stored key below ``key``."""
        return self._neighbour(key, above=False)

    def visualize(self) -> str:
        """Return the tree. ``L`` is a left child and ``R`` is a right child."""
        if self._root is None:
            return "empty"
        lines: list[str] = []
        self._draw(self._root, "", is_last=True, is_root=True, side="", lines=lines)
        return "\n".join(lines)

    def _insert(self, node: _Node[KeyT, ValueT] | None, key: KeyT, value: ValueT, has_value: bool) -> _Node[KeyT, ValueT]:
        if node is None:
            self._size += 1
            return self._repair(_Node(key, value, has_value=has_value))
        if key < node.key:
            node.left = self._insert(node.left, key, value, has_value)
        elif node.key < key:
            node.right = self._insert(node.right, key, value, has_value)
        else:
            raise DuplicateKeyError(f"Key {key!r} is already in the tree.")
        return self._repair(node)

    def _delete(self, node: _Node[KeyT, ValueT] | None, key: KeyT) -> _Node[KeyT, ValueT] | None:
        if node is None:
            raise KeyNotFoundError(f"Key {key!r} was not found.")
        if key < node.key:
            node.left = self._delete(node.left, key)
        elif node.key < key:
            node.right = self._delete(node.right, key)
        elif node.left is not None and node.right is not None:
            successor = self._minimum_node(node.right)
            node.key = successor.key
            node.value = successor.value
            node.has_value = successor.has_value
            node.right = self._delete(node.right, successor.key)
        else:
            self._size -= 1
            return node.left if node.right is None else node.right
        return self._repair(node)

    def _repair(self, node: _Node[KeyT, ValueT]) -> _Node[KeyT, ValueT]:
        return node

    def _find(self, key: KeyT) -> _Node[KeyT, ValueT] | None:
        node = self._root
        while node is not None:
            if key < node.key:
                node = node.left
            elif node.key < key:
                node = node.right
            else:
                return node
        return None

    def _minimum_node(self, node: _Node[KeyT, ValueT]) -> _Node[KeyT, ValueT]:
        while node.left is not None:
            node = node.left
        return node

    def _maximum_node(self, node: _Node[KeyT, ValueT]) -> _Node[KeyT, ValueT]:
        while node.right is not None:
            node = node.right
        return node

    def _neighbour(self, key: KeyT, *, above: bool) -> KeyT:
        node = self._find(key)
        if node is None:
            raise KeyNotFoundError(f"Key {key!r} was not found.")
        if above and node.right is not None:
            return self._minimum_node(node.right).key
        if not above and node.left is not None:
            return self._maximum_node(node.left).key
        chosen: _Node[KeyT, ValueT] | None = None
        current = self._root
        while current is not None and not _equal(current.key, key):
            if key < current.key:
                if above:
                    chosen = current
                current = current.left
            else:
                if not above:
                    chosen = current
                current = current.right
        if chosen is None:
            relation = "successor" if above else "predecessor"
            raise KeyNotFoundError(f"Key {key!r} has no {relation}.")
        return chosen.key

    def _inorder(self, node: _Node[KeyT, ValueT] | None) -> Iterator[KeyT]:
        if node is None:
            return
        yield from self._inorder(node.left)
        yield node.key
        yield from self._inorder(node.right)

    def _items(self, node: _Node[KeyT, ValueT] | None) -> Iterator[tuple[KeyT, ValueT]]:
        if node is None:
            return
        yield from self._items(node.left)
        yield (node.key, node.value)
        yield from self._items(node.right)

    def _draw(self, node: _Node[KeyT, ValueT], prefix: str, *, is_last: bool, is_root: bool, side: str, lines: list[str]) -> None:
        connector = "" if is_root else ("└── " if is_last else "├── ")
        label = "" if is_root else f"{side} "
        lines.append(f"{prefix}{connector}{label}{_node_text(node)}")
        child_prefix = prefix if is_root else prefix + ("    " if is_last else "│   ")
        present = [(child, child_side) for child, child_side in ((node.left, "L"), (node.right, "R")) if child is not None]
        for index, (child, child_side) in enumerate(present):
            self._draw(child, child_prefix, is_last=index == len(present) - 1, is_root=False, side=child_side, lines=lines)


class AVLTree(BinarySearchTree[KeyT, ValueT]):
    """A binary search tree that stays balanced after every insert and delete."""

    def _repair(self, node: _Node[KeyT, ValueT]) -> _Node[KeyT, ValueT]:
        _update(node)
        balance = _balance(node)
        if balance > 1:
            assert node.left is not None
            if _balance(node.left) < 0:
                node.left = _rotate_left(node.left)
            return _rotate_right(node)
        if balance < -1:
            assert node.right is not None
            if _balance(node.right) > 0:
                node.right = _rotate_right(node.right)
            return _rotate_left(node)
        return node


def _stored_value(key: KeyT, value: ValueT | object) -> tuple[ValueT, bool]:
    if value is _MISSING:
        return cast(ValueT, key), False
    return cast(ValueT, value), True


def _node_text(node: _Node[KeyT, ValueT]) -> str:
    if node.has_value:
        return f"[{node.key}]: {node.value}"
    return f"[{node.key}]"
