"""Binary search tree and AVL tree behaviour."""

from __future__ import annotations

import pytest

from lupaxa.tree_structures import AVLTree, BinarySearchTree, BTree, DuplicateKeyError, EmptyTreeError, KeyNotFoundError, RedBlackTree, SegmentTree
from lupaxa.tree_structures.trees import _Node


def _heights(node: _Node[int, int] | None) -> int:
    if node is None:
        return 0
    left = _heights(node.left)
    right = _heights(node.right)
    assert abs(left - right) <= 1
    assert node.height == 1 + max(left, right)
    return node.height


def test_search_tree_orders_keys_and_rejects_duplicates() -> None:
    tree = BinarySearchTree([4, 2, 6, 1, 3, 5])
    assert list(tree) == [1, 2, 3, 4, 5, 6]
    assert len(tree) == 6
    assert 3 in tree
    assert 9 not in tree
    assert tree.lookup(3) == 3
    assert tree.minimum() == 1
    assert tree.maximum() == 6
    assert tree.visualize() == "\n".join(
        [
            "[4]",
            "├── L [2]",
            "│   ├── L [1]",
            "│   └── R [3]",
            "└── R [6]",
            "    └── L [5]",
        ]
    )
    with pytest.raises(DuplicateKeyError, match="Key 4 is already in the tree."):
        tree.insert(4)


def test_delete_replaces_a_key_that_has_two_children() -> None:
    tree = BinarySearchTree([2, 1, 4, 3, 5])
    tree.delete(2)
    assert list(tree) == [1, 3, 4, 5]
    assert len(tree) == 4
    tree.delete(1)
    tree.delete(5)
    assert list(tree) == [3, 4]
    with pytest.raises(KeyNotFoundError, match="Key 9 was not found.") as caught:
        tree.delete(9)
    assert isinstance(caught.value, KeyError)
    assert str(caught.value) == "Key 9 was not found."


def test_empty_tree_reports_itself() -> None:
    tree = BinarySearchTree[int, int]()
    assert len(tree) == 0
    assert list(tree) == []
    assert tree.visualize() == "empty"
    with pytest.raises(EmptyTreeError, match="The tree is empty."):
        tree.minimum()
    with pytest.raises(EmptyTreeError, match="The tree is empty."):
        tree.maximum()
    with pytest.raises(KeyNotFoundError, match="Key 1 was not found."):
        tree.lookup(1)


def test_avl_tree_balances_sorted_inserts_and_deletes() -> None:
    tree = AVLTree([1, 2, 3])
    assert tree.visualize() == "\n".join(["[2]", "├── L [1]", "└── R [3]"])
    grown = AVLTree(range(1, 32))
    assert list(grown) == list(range(1, 32))
    assert grown._root is not None
    assert _heights(grown._root) <= 5
    for key in (1, 2, 3, 16, 31):
        grown.delete(key)
    assert grown._root is not None
    _heights(grown._root)
    assert list(grown) == [key for key in range(1, 32) if key not in {1, 2, 3, 16, 31}]
    assert grown.minimum() == 4
    assert grown.maximum() == 30


def test_values_and_neighbour_keys() -> None:
    tree = BinarySearchTree[int, str]()
    tree.insert(2, "two")
    tree.insert(1, "one")
    tree.insert(3, "three")
    assert tree.lookup(2) == "two"
    assert list(tree.items()) == [(1, "one"), (2, "two"), (3, "three")]
    assert tree.successor(2) == 3
    assert tree.predecessor(2) == 1
    assert "two" in tree.visualize()
    with pytest.raises(KeyNotFoundError, match="Key 3 has no successor."):
        tree.successor(3)
    with pytest.raises(KeyNotFoundError, match="Key 1 has no predecessor."):
        tree.predecessor(1)


def _assert_red_black(tree: RedBlackTree[int, int]) -> None:
    def walk(node: _Node[int, int] | None) -> int:
        if node is None:
            return 1
        assert node.color in {"red", "black"}
        if node.color == "red":
            assert node.left is None or node.left.color == "black"
            assert node.right is None or node.right.color == "black"
        if node.left is not None:
            assert node.left.parent is node
        if node.right is not None:
            assert node.right.parent is node
        black_left = walk(node.left)
        black_right = walk(node.right)
        assert black_left == black_right
        return black_left + (node.color == "black")

    assert tree._root is None or tree._root.color == "black"
    walk(tree._root)


def test_red_black_tree_keeps_its_colour_rules() -> None:
    tree = RedBlackTree(range(1, 64))
    _assert_red_black(tree)
    for key in range(1, 64, 3):
        tree.delete(key)
    _assert_red_black(tree)
    assert list(tree) == [key for key in range(1, 64) if key % 3 != 1]
    assert tree.lookup(2) == 2


def test_btree_deletes_and_keeps_sorted_order() -> None:
    tree = BTree(range(1, 40), minimum_degree=3)
    assert tree.lookup(8) == 8
    for key in range(1, 40, 2):
        tree.delete(key)
    assert list(tree) == list(range(2, 40, 2))
    assert tree.successor(4) == 6
    assert tree.visualize() != "empty"
    with pytest.raises(ValueError, match="Minimum degree must be at least 2."):
        BTree(minimum_degree=1)


def test_segment_tree_queries_a_range() -> None:
    tree = SegmentTree([1, 2, 3, 4])
    assert tree.query(0, 4) == 10
    assert tree.query(1, 3) == 5
    tree.update(2, 10)
    assert tree.query(0, 4) == 17
    assert SegmentTree([3, 1, 4], operation="min").query(0, 3) == 1
    assert SegmentTree([3, 1, 4], operation="max").query(0, 2) == 3
    with pytest.raises(IndexError, match="Index 4 is outside the tree."):
        tree.update(4, 1)
    with pytest.raises(ValueError, match="Operation must be sum, min, or max."):
        SegmentTree([1], operation="average")
