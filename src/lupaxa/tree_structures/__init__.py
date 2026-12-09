"""Search trees, an AVL tree, a red-black tree, a B-tree, and a segment tree.

The PyPI distribution name is ``lupaxa-tree-structures``. Import this package as ``lupaxa.tree_structures``. There are no runtime dependencies.
"""

from __future__ import annotations

from lupaxa.tree_structures.btree import BTree
from lupaxa.tree_structures.exceptions import DuplicateKeyError, EmptyTreeError, KeyNotFoundError
from lupaxa.tree_structures.red_black import RedBlackTree
from lupaxa.tree_structures.segment import SegmentTree
from lupaxa.tree_structures.trees import AVLTree, BinarySearchTree
from lupaxa.tree_structures.version import __version__, get_version

__all__ = [
    "AVLTree",
    "BTree",
    "BinarySearchTree",
    "DuplicateKeyError",
    "EmptyTreeError",
    "KeyNotFoundError",
    "RedBlackTree",
    "SegmentTree",
    "__version__",
    "get_version",
]
