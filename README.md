<p align="center">
  <a href="https://github.com/lupaxa-developers-toolbox">
    <img src="https://raw.githubusercontent.com/the-lupaxa-project/brand-assets/master/logos/organisations/developers-toolbox/readme-logo.png" alt="Developers Toolbox" />
  </a>
</p>

<h1 align="center">Tree Structures</h1>

Tree Structures provides search trees, an AVL tree, a red-black tree, a B-tree, and a segment tree.
The search trees store ordered keys and can draw themselves as text.

The PyPI name is `lupaxa-tree-structures`. The import path is `lupaxa.tree_structures`.

`BinarySearchTree`, `AVLTree`, `RedBlackTree`, and `BTree` share one map.
`insert(key)` stores the key as its own value. `insert(key, value)` stores a separate value, and `lookup(key)` returns it.
`items()` yields `(key, value)` pairs in sorted order. Iteration yields the keys only, so `list(tree)` is the sorted keys.
`key in tree` reports whether the key is present. `len(tree)` is the number of keys.
A constructor argument can be any iterable of keys, or omitted for an empty tree. A second insert of the same key raises `DuplicateKeyError`.

## Install

```bash
pip install lupaxa-tree-structures
```

Requires Python 3.11 or newer.

From a checkout of this repository:

```bash
pip install -e .
```

## Binary Search Tree

`BinarySearchTree` keeps a smaller key on the left and a larger key on the right.
`minimum()` is the smallest key. `maximum()` is the largest.
`successor(key)` is the next stored key above it, and `predecessor(key)` is the next one below.
`delete(key)` removes that key. A key with two children is replaced by its successor, and the stored value moves with it.

```python
from lupaxa.tree_structures import BinarySearchTree

tree = BinarySearchTree([4, 2, 6, 1, 3, 5])
tree.insert(7)
tree.delete(2)
print(tree.minimum(), tree.maximum())
print(list(tree))
print(3 in tree, 9 in tree)
print(tree.lookup(3))
print(tree.visualize())
```

```text
1 7
[1, 3, 4, 5, 6, 7]
True False
3
[4]
├── L [3]
│   └── L [1]
└── R [6]
    ├── L [5]
    └── R [7]
```

`L` is the left child and `R` is the right child. An empty tree draws as `empty`.

## Stored Values

Pass the value as the second argument. The drawing places it after the key.

```python
tree = BinarySearchTree()
tree.insert(2, "two")
tree.insert(1, "one")
tree.insert(3, "three")
print(tree.lookup(2))
print(list(tree.items()))
print(tree.successor(2))
print(tree.predecessor(2))
print(tree.visualize())
```

```text
two
[(1, 'one'), (2, 'two'), (3, 'three')]
3
1
[2]: two
├── L [1]: one
└── R [3]: three
```

`AVLTree`, `RedBlackTree`, and `BTree` accept the same `(key, value)` pair.

## AVL Tree

`AVLTree` has the same methods. Insert and delete keep the tree balanced, so a run of sorted keys does not become a single long branch.

```python
from lupaxa.tree_structures import AVLTree

tree = AVLTree([1, 2, 3])
print(list(tree))
print(tree.visualize())
```

```text
[1, 2, 3]
[2]
├── L [1]
└── R [3]
```

## Red-Black Tree

`RedBlackTree` has the same methods. Red and black links keep the tree balanced after every insert and delete.
The drawing shows the shape. It does not print the colour of a node.

```python
from lupaxa.tree_structures import RedBlackTree

tree = RedBlackTree(range(1, 8))
print(list(tree))
print(tree.lookup(4))
print(tree.visualize())
```

```text
[1, 2, 3, 4, 5, 6, 7]
4
[2]
├── L [1]
└── R [4]
    ├── L [3]
    └── R [6]
        ├── L [5]
        └── R [7]
```

## B-Tree

`BTree` keeps several keys in each node. `minimum_degree` is the smallest number of children an internal node may have, other than the root.
The default is `2`. A node holds at most `2 * minimum_degree - 1` keys. The drawing lists the keys in one node from left to right, then the children under that node.

```python
from lupaxa.tree_structures import BTree

tree = BTree([1, 2, 3, 4], minimum_degree=2)
print(tree.lookup(3))
print(list(tree))
print(tree.visualize())
```

```text
3
[1, 2, 3, 4]
[2]
├── [1]
└── [3 4]
```

A stored value is drawn inside the node, as in `[1: one 2: two]`. `successor` and `predecessor` walk the keys in sorted order:

```python
wide = BTree(range(1, 8), minimum_degree=2)
print(wide.successor(4))
print(wide.predecessor(4))
print(wide.visualize())
```

```text
5
3
[2 4]
├── [1]
├── [3]
└── [5 6 7]
```

## Segment Tree

`SegmentTree` answers range queries over a fixed list of numbers. It is separate from the search trees.
`operation` is `sum`, `min`, or `max`. The default is `sum`.
`query(start, end)` uses a half-open range, the same shape as a slice. `update(index, value)` replaces one number.
Every stored number and every query result is a float. `len` is the length of the original list.

```python
from lupaxa.tree_structures import SegmentTree

totals = SegmentTree([1, 2, 3, 4])
print(totals.query(0, 4))
print(totals.query(1, 3))
totals.update(2, 10)
print(totals.query(0, 4))
print(SegmentTree([3, 1, 4], operation="min").query(0, 3))
print(SegmentTree([3, 1, 4], operation="max").query(0, 2))
```

```text
10.0
5.0
17.0
1.0
3.0
```

`query(1, 3)` is `2 + 3`. After `update(2, 10)` the whole list is `1, 2, 10, 4`, and the sum is `17.0`.
The minimum of `[3, 1, 4]` is `1.0`. The maximum of the first two numbers is `3.0`.

## Errors

A duplicate key raises `DuplicateKeyError`:

```python
from lupaxa.tree_structures import BinarySearchTree, DuplicateKeyError

tree = BinarySearchTree([4])
try:
    tree.insert(4)
except DuplicateKeyError as err:
    print(err)
```

```text
Key 4 is already in the tree.
```

A missing key raises `KeyNotFoundError`, which is a `KeyError`. Printing it shows the message once:

```text
Key 9 was not found.
```

`lookup`, `delete`, `successor`, and `predecessor` use that same error when the key is absent.
`successor` and `predecessor` also use it when the key is stored but the neighbour is not:

```text
Key 3 has no successor.
Key 1 has no predecessor.
```

`minimum()` and `maximum()` on an empty search tree raise `EmptyTreeError`:

```text
The tree is empty.
```

A B-tree degree below `2` raises `ValueError`:

```text
Minimum degree must be at least 2.
```

A segment tree needs at least one value. `operation` must be `sum`, `min`, or `max`.

```text
A segment tree needs at least one value.
Operation must be sum, min, or max.
```

An index or a half-open range outside the segment tree raises `IndexError`:

```text
Index 4 is outside the tree.
Range 1:1 is outside the tree.
```

<a href="https://github.com/the-lupaxa-project">
  <img src="https://raw.githubusercontent.com/the-lupaxa-project/brand-assets/master/logos/components/footer-for-child-orgs.svg" alt="The Lupaxa Project Footer" width="100%" />
</a>
