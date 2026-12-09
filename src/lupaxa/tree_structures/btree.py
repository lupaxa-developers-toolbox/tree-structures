"""A B-tree with the same map operations as the binary search tree."""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from typing import Generic, cast

from lupaxa.tree_structures.exceptions import DuplicateKeyError, EmptyTreeError, KeyNotFoundError
from lupaxa.tree_structures.trees import _MISSING, KeyT, ValueT, _equal, _stored_value


class _BNode(Generic[KeyT, ValueT]):
    __slots__ = ("children", "has_value", "keys", "leaf", "values")

    def __init__(self, *, leaf: bool) -> None:
        self.leaf = leaf
        self.keys: list[KeyT] = []
        self.values: list[ValueT] = []
        self.has_value: list[bool] = []
        self.children: list[_BNode[KeyT, ValueT]] = []


class BTree(Generic[KeyT, ValueT]):
    """A balanced multi-way search tree.

    ``minimum_degree`` is the smallest number of children an internal node may have, other than the root.
    """

    def __init__(self, keys: Iterable[KeyT] | None = None, *, minimum_degree: int = 2) -> None:
        if minimum_degree < 2:
            raise ValueError("Minimum degree must be at least 2.")
        self.minimum_degree = minimum_degree
        self._root: _BNode[KeyT, ValueT] = _BNode(leaf=True)
        self._size = 0
        if keys is not None:
            for key in keys:
                self.insert(key)

    def __len__(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[KeyT]:
        if self._size == 0:
            return
        yield from self._inorder(self._root)

    def __contains__(self, key: object) -> bool:
        try:
            return self._find_node(cast(KeyT, key)) is not None
        except TypeError:
            return False

    def insert(self, key: KeyT, value: ValueT | object = _MISSING) -> None:
        """Store ``key``. A second argument stores that value. A repeated key raises ``DuplicateKeyError``."""
        stored: ValueT
        stored, has_value = _stored_value(key, value)
        if len(self._root.keys) == self._max_keys:
            grown: _BNode[KeyT, ValueT] = _BNode(leaf=False)
            grown.children.append(self._root)
            self._split_child(grown, 0)
            self._root = grown
        self._insert_nonfull(self._root, key, stored, has_value)
        self._size += 1

    def delete(self, key: KeyT) -> None:
        """Remove ``key``. A missing key raises ``KeyNotFoundError``."""
        if self._find_node(key) is None:
            raise KeyNotFoundError(f"Key {key!r} was not found.")
        self._delete(self._root, key)
        self._size -= 1
        if not self._root.keys and not self._root.leaf:
            self._root = self._root.children[0]

    def lookup(self, key: KeyT) -> ValueT:
        """Return the value stored for ``key``."""
        found = self._find_node(key)
        if found is None:
            raise KeyNotFoundError(f"Key {key!r} was not found.")
        node, index = found
        return node.values[index]

    def items(self) -> Iterator[tuple[KeyT, ValueT]]:
        """Yield each key and its value in sorted order."""
        if self._size == 0:
            return
        yield from self._item_order(self._root)

    def minimum(self) -> KeyT:
        """Return the smallest key."""
        if self._size == 0:
            raise EmptyTreeError("The tree is empty.")
        return self._minimum_item(self._root)[0]

    def maximum(self) -> KeyT:
        """Return the largest key."""
        if self._size == 0:
            raise EmptyTreeError("The tree is empty.")
        return self._maximum_item(self._root)[0]

    def successor(self, key: KeyT) -> KeyT:
        """Return the next stored key above ``key``."""
        return self._neighbour(key, above=True)

    def predecessor(self, key: KeyT) -> KeyT:
        """Return the next stored key below ``key``."""
        return self._neighbour(key, above=False)

    def visualize(self) -> str:
        """Return each node and the children under it, from left to right."""
        if self._size == 0:
            return "empty"
        lines: list[str] = []
        self._draw(self._root, "", is_last=True, is_root=True, lines=lines)
        return "\n".join(lines)

    @property
    def _max_keys(self) -> int:
        return 2 * self.minimum_degree - 1

    def _insert_nonfull(self, node: _BNode[KeyT, ValueT], key: KeyT, value: ValueT, has_value: bool) -> None:
        index = self._index_of(node, key)
        if index < len(node.keys) and _equal(node.keys[index], key):
            raise DuplicateKeyError(f"Key {key!r} is already in the tree.")
        if node.leaf:
            node.keys.insert(index, key)
            node.values.insert(index, value)
            node.has_value.insert(index, has_value)
            return
        if len(node.children[index].keys) == self._max_keys:
            self._split_child(node, index)
            if _equal(node.keys[index], key):
                raise DuplicateKeyError(f"Key {key!r} is already in the tree.")
            if node.keys[index] < key:
                index += 1
        self._insert_nonfull(node.children[index], key, value, has_value)

    def _split_child(self, parent: _BNode[KeyT, ValueT], index: int) -> None:
        degree = self.minimum_degree
        full = parent.children[index]
        sibling: _BNode[KeyT, ValueT] = _BNode(leaf=full.leaf)
        sibling.keys = full.keys[degree:]
        sibling.values = full.values[degree:]
        sibling.has_value = full.has_value[degree:]
        median_key = full.keys[degree - 1]
        median_value = full.values[degree - 1]
        median_has = full.has_value[degree - 1]
        full.keys = full.keys[: degree - 1]
        full.values = full.values[: degree - 1]
        full.has_value = full.has_value[: degree - 1]
        if not full.leaf:
            sibling.children = full.children[degree:]
            full.children = full.children[:degree]
        parent.keys.insert(index, median_key)
        parent.values.insert(index, median_value)
        parent.has_value.insert(index, median_has)
        parent.children.insert(index + 1, sibling)

    def _delete(self, node: _BNode[KeyT, ValueT], key: KeyT) -> None:
        index = self._index_of(node, key)
        if index < len(node.keys) and _equal(node.keys[index], key):
            if node.leaf:
                del node.keys[index]
                del node.values[index]
                del node.has_value[index]
                return
            if len(node.children[index].keys) >= self.minimum_degree:
                replacement = self._maximum_item(node.children[index])
                node.keys[index], node.values[index], node.has_value[index] = replacement
                self._delete(node.children[index], replacement[0])
                return
            if len(node.children[index + 1].keys) >= self.minimum_degree:
                replacement = self._minimum_item(node.children[index + 1])
                node.keys[index], node.values[index], node.has_value[index] = replacement
                self._delete(node.children[index + 1], replacement[0])
                return
            self._merge(node, index)
            self._delete(node.children[index], key)
            return
        if node.leaf:
            raise KeyNotFoundError(f"Key {key!r} was not found.")
        index = self._ensure_child(node, index)
        self._delete(node.children[index], key)

    def _ensure_child(self, node: _BNode[KeyT, ValueT], index: int) -> int:
        if len(node.children[index].keys) >= self.minimum_degree:
            return index
        if index > 0 and len(node.children[index - 1].keys) >= self.minimum_degree:
            self._borrow_left(node, index)
            return index
        if index < len(node.children) - 1 and len(node.children[index + 1].keys) >= self.minimum_degree:
            self._borrow_right(node, index)
            return index
        if index < len(node.children) - 1:
            self._merge(node, index)
            return index
        self._merge(node, index - 1)
        return index - 1

    def _borrow_left(self, node: _BNode[KeyT, ValueT], index: int) -> None:
        child = node.children[index]
        sibling = node.children[index - 1]
        child.keys.insert(0, node.keys[index - 1])
        child.values.insert(0, node.values[index - 1])
        child.has_value.insert(0, node.has_value[index - 1])
        node.keys[index - 1] = sibling.keys.pop()
        node.values[index - 1] = sibling.values.pop()
        node.has_value[index - 1] = sibling.has_value.pop()
        if not child.leaf:
            child.children.insert(0, sibling.children.pop())

    def _borrow_right(self, node: _BNode[KeyT, ValueT], index: int) -> None:
        child = node.children[index]
        sibling = node.children[index + 1]
        child.keys.append(node.keys[index])
        child.values.append(node.values[index])
        child.has_value.append(node.has_value[index])
        node.keys[index] = sibling.keys.pop(0)
        node.values[index] = sibling.values.pop(0)
        node.has_value[index] = sibling.has_value.pop(0)
        if not child.leaf:
            child.children.append(sibling.children.pop(0))

    def _merge(self, node: _BNode[KeyT, ValueT], index: int) -> None:
        child = node.children[index]
        sibling = node.children[index + 1]
        child.keys.append(node.keys.pop(index))
        child.values.append(node.values.pop(index))
        child.has_value.append(node.has_value.pop(index))
        child.keys.extend(sibling.keys)
        child.values.extend(sibling.values)
        child.has_value.extend(sibling.has_value)
        if not child.leaf:
            child.children.extend(sibling.children)
        del node.children[index + 1]

    def _find_node(self, key: KeyT) -> tuple[_BNode[KeyT, ValueT], int] | None:
        node: _BNode[KeyT, ValueT] | None = self._root
        while node is not None:
            index = self._index_of(node, key)
            if index < len(node.keys) and _equal(node.keys[index], key):
                return node, index
            if node.leaf:
                return None
            node = node.children[index]
        return None

    def _index_of(self, node: _BNode[KeyT, ValueT], key: KeyT) -> int:
        index = 0
        while index < len(node.keys) and node.keys[index] < key:
            index += 1
        return index

    def _minimum_item(self, node: _BNode[KeyT, ValueT]) -> tuple[KeyT, ValueT, bool]:
        while not node.leaf:
            node = node.children[0]
        return node.keys[0], node.values[0], node.has_value[0]

    def _maximum_item(self, node: _BNode[KeyT, ValueT]) -> tuple[KeyT, ValueT, bool]:
        while not node.leaf:
            node = node.children[-1]
        return node.keys[-1], node.values[-1], node.has_value[-1]

    def _neighbour(self, key: KeyT, *, above: bool) -> KeyT:
        found = False
        previous: KeyT | None = None
        for current in self:
            if _equal(current, key):
                found = True
                if not above:
                    break
                continue
            if found and above:
                return current
            previous = current
        if not found:
            raise KeyNotFoundError(f"Key {key!r} was not found.")
        if not above and previous is not None and not _equal(previous, key):
            return previous
        relation = "successor" if above else "predecessor"
        raise KeyNotFoundError(f"Key {key!r} has no {relation}.")

    def _inorder(self, node: _BNode[KeyT, ValueT]) -> Iterator[KeyT]:
        if node.leaf:
            yield from node.keys
            return
        for index, key in enumerate(node.keys):
            yield from self._inorder(node.children[index])
            yield key
        yield from self._inorder(node.children[-1])

    def _item_order(self, node: _BNode[KeyT, ValueT]) -> Iterator[tuple[KeyT, ValueT]]:
        if node.leaf:
            yield from zip(node.keys, node.values, strict=True)
            return
        for index, key in enumerate(node.keys):
            yield from self._item_order(node.children[index])
            yield key, node.values[index]
        yield from self._item_order(node.children[-1])

    def _draw(self, node: _BNode[KeyT, ValueT], prefix: str, *, is_last: bool, is_root: bool, lines: list[str]) -> None:
        connector = "" if is_root else ("└── " if is_last else "├── ")
        body = " ".join(_entry_text(node.keys[index], node.values[index], node.has_value[index]) for index in range(len(node.keys)))
        lines.append(f"{prefix}{connector}[{body}]")
        if node.leaf:
            return
        child_prefix = prefix if is_root else prefix + ("    " if is_last else "│   ")
        for index, child in enumerate(node.children):
            self._draw(child, child_prefix, is_last=index == len(node.children) - 1, is_root=False, lines=lines)


def _entry_text(key: KeyT, value: ValueT, has_value: bool) -> str:
    if has_value:
        return f"{key}: {value}"
    return str(key)
