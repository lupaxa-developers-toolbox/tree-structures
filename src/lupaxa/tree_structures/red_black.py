"""A red-black tree with the same map operations as the binary search tree."""

from __future__ import annotations

from lupaxa.tree_structures.exceptions import DuplicateKeyError, KeyNotFoundError
from lupaxa.tree_structures.trees import _MISSING, BinarySearchTree, KeyT, ValueT, _Node, _stored_value


class RedBlackTree(BinarySearchTree[KeyT, ValueT]):
    """A binary search tree whose red and black links keep it balanced."""

    def insert(self, key: KeyT, value: ValueT | object = _MISSING) -> None:
        """Store ``key``. A second argument stores that value. A repeated key raises ``DuplicateKeyError``."""
        stored: ValueT
        stored, has_value = _stored_value(key, value)
        node = _Node(key, stored, has_value=has_value)
        node.color = "red"
        parent: _Node[KeyT, ValueT] | None = None
        current = self._root
        while current is not None:
            parent = current
            if key < current.key:
                current = current.left
            elif current.key < key:
                current = current.right
            else:
                raise DuplicateKeyError(f"Key {key!r} is already in the tree.")
        node.parent = parent
        if parent is None:
            self._root = node
        elif key < parent.key:
            parent.left = node
        else:
            parent.right = node
        self._size += 1
        self._insert_fix(node)

    def delete(self, key: KeyT) -> None:
        """Remove ``key``. A missing key raises ``KeyNotFoundError``."""
        node = self._find(key)
        if node is None:
            raise KeyNotFoundError(f"Key {key!r} was not found.")
        self._size -= 1
        original = node.color
        if node.left is None:
            replacement = node.right
            parent = node.parent
            from_left = parent is not None and node is parent.left
            self._transplant(node, replacement)
            if original == "black":
                self._delete_fix(replacement, parent if replacement is None else replacement.parent, from_left=from_left)
            return
        if node.right is None:
            replacement = node.left
            parent = node.parent
            from_left = parent is not None and node is parent.left
            self._transplant(node, replacement)
            if original == "black":
                self._delete_fix(replacement, parent if replacement is None else replacement.parent, from_left=from_left)
            return
        successor = self._minimum_node(node.right)
        original = successor.color
        replacement = successor.right
        if successor.parent is node:
            parent = successor
            from_left = False
            if replacement is not None:
                replacement.parent = successor
        else:
            parent = successor.parent
            from_left = parent is not None and successor is parent.left
            self._transplant(successor, successor.right)
            successor.right = node.right
            assert successor.right is not None
            successor.right.parent = successor
        self._transplant(node, successor)
        successor.left = node.left
        assert successor.left is not None
        successor.left.parent = successor
        successor.color = node.color
        if original == "black":
            self._delete_fix(replacement, parent, from_left=from_left)

    def _insert_fix(self, node: _Node[KeyT, ValueT]) -> None:
        while node.parent is not None and node.parent.color == "red":
            parent = node.parent
            grand = parent.parent
            assert grand is not None
            if parent is grand.left:
                uncle = grand.right
                if uncle is not None and uncle.color == "red":
                    parent.color = "black"
                    uncle.color = "black"
                    grand.color = "red"
                    node = grand
                    continue
                if node is parent.right:
                    self._rotate_left(parent)
                    node = parent
                    rotated = node.parent
                    assert rotated is not None
                    parent = rotated
                    grand = parent.parent
                    assert grand is not None
                parent.color = "black"
                grand.color = "red"
                self._rotate_right(grand)
            else:
                uncle = grand.left
                if uncle is not None and uncle.color == "red":
                    parent.color = "black"
                    uncle.color = "black"
                    grand.color = "red"
                    node = grand
                    continue
                if node is parent.left:
                    self._rotate_right(parent)
                    node = parent
                    rotated = node.parent
                    assert rotated is not None
                    parent = rotated
                    grand = parent.parent
                    assert grand is not None
                parent.color = "black"
                grand.color = "red"
                self._rotate_left(grand)
        assert self._root is not None
        self._root.color = "black"

    def _delete_fix(self, node: _Node[KeyT, ValueT] | None, parent: _Node[KeyT, ValueT] | None, *, from_left: bool) -> None:
        while node is not self._root and _black(node) and parent is not None:
            if from_left:
                sibling = parent.right
                if sibling is not None and sibling.color == "red":
                    sibling.color = "black"
                    parent.color = "red"
                    self._rotate_left(parent)
                    sibling = parent.right
                if _black_children(sibling):
                    if sibling is not None:
                        sibling.color = "red"
                    node = parent
                    parent = node.parent
                    from_left = parent is not None and node is parent.left
                else:
                    assert sibling is not None
                    if _black(sibling.right):
                        if sibling.left is not None:
                            sibling.left.color = "black"
                        sibling.color = "red"
                        self._rotate_right(sibling)
                        sibling = parent.right
                    assert sibling is not None
                    sibling.color = parent.color
                    parent.color = "black"
                    if sibling.right is not None:
                        sibling.right.color = "black"
                    self._rotate_left(parent)
                    node = self._root
                    parent = None
            else:
                sibling = parent.left
                if sibling is not None and sibling.color == "red":
                    sibling.color = "black"
                    parent.color = "red"
                    self._rotate_right(parent)
                    sibling = parent.left
                if _black_children(sibling):
                    if sibling is not None:
                        sibling.color = "red"
                    node = parent
                    parent = node.parent
                    from_left = parent is not None and node is parent.left
                else:
                    assert sibling is not None
                    if _black(sibling.left):
                        if sibling.right is not None:
                            sibling.right.color = "black"
                        sibling.color = "red"
                        self._rotate_left(sibling)
                        sibling = parent.left
                    assert sibling is not None
                    sibling.color = parent.color
                    parent.color = "black"
                    if sibling.left is not None:
                        sibling.left.color = "black"
                    self._rotate_right(parent)
                    node = self._root
                    parent = None
        if node is not None:
            node.color = "black"

    def _transplant(self, removed: _Node[KeyT, ValueT], replacement: _Node[KeyT, ValueT] | None) -> None:
        parent = removed.parent
        if parent is None:
            self._root = replacement
        elif removed is parent.left:
            parent.left = replacement
        else:
            parent.right = replacement
        if replacement is not None:
            replacement.parent = parent

    def _rotate_left(self, node: _Node[KeyT, ValueT]) -> None:
        child = node.right
        assert child is not None
        node.right = child.left
        if child.left is not None:
            child.left.parent = node
        child.parent = node.parent
        if node.parent is None:
            self._root = child
        elif node is node.parent.left:
            node.parent.left = child
        else:
            node.parent.right = child
        child.left = node
        node.parent = child

    def _rotate_right(self, node: _Node[KeyT, ValueT]) -> None:
        child = node.left
        assert child is not None
        node.left = child.right
        if child.right is not None:
            child.right.parent = node
        child.parent = node.parent
        if node.parent is None:
            self._root = child
        elif node is node.parent.left:
            node.parent.left = child
        else:
            node.parent.right = child
        child.right = node
        node.parent = child


def _black(node: _Node[KeyT, ValueT] | None) -> bool:
    return node is None or node.color == "black"


def _black_children(node: _Node[KeyT, ValueT] | None) -> bool:
    return node is None or (_black(node.left) and _black(node.right))
