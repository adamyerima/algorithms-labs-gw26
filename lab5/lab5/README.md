---
layout: default
title: Lab 5
nav_order: 6
---

# CSCI 3212 Lab 5: AVL Tree Deletion and Rebalancing

In this lab, you will extend your AVL tree implementation from Lab 4 by implementing
deletion with post-deletion rebalancing. You will trace and implement AVL deletion,
analyze why deletions require more complex rebalancing than insertions, and
empirically compare insertion and deletion cost.

This lab reuses the pointer-based linked AVL trees and rotation infrastructure
from Lab 4. Deletion follows the same three BST deletion cases (0, 1, 2 children),
then rebalances every ancestor of the deleted node on the way up toward the root.
Unlike insertion, a single deletion can trigger **multiple independent rotations**
at different ancestors.

## Files and deliverables

| File | Your work |
|---|---|
| `README.md` | Complete the trace tables and written responses in your lab notes or a copy of this file |
| `avl_practice.py` | Implement `avl_delete` and complete the rebalancing loop; rotation functions from Lab 4 are provided |
| `lab_checks.py` | Provided checks and profiling demonstration; do not edit |

- [x] Part 1: AVL deletion strategy, rebalancing pass conceptual understanding
- [x] Part 2: Deletion traces (single rotation, double rotation, multiple rotations)
- [x] Part 3: Implement `avl_delete` with post-deletion rebalancing
- [x] Part 4: Analyze and compare insertion vs. deletion cost
- [x] Run the practice file and resolve all failed checks.

Keep the function names and parameters unchanged. The provided checks inspect
pointer identities, in-order traversals, parent references, node heights, and
balance factors directly.

---

## Part 1: AVL Deletion Strategy

### Why deletion is harder than insertion

In Lab 4, AVL insertion was structured as: **insert → walk ancestors up → fix at most one violation**.
A single insertion creates a single "problem zone" (the inserted key's ancestors),
and one rotation fixes the entire subtree.

AVL deletion is fundamentally different:

1. **Multiple violation zones:** Deleting a node can cause imbalances at multiple
   ancestors simultaneously.
2. **Cascading rebalancing:** After fixing an imbalance at ancestor $z$ with a rotation,
   the rotated subtree may have a different height than before. This can cause a new
   imbalance higher up.
3. **Propagate further:** Unlike insertion (which stops after one rotation), deletion
   must check every ancestor all the way to the root. After each rotation, the
   rebalancing loop continues.

**Key insight:** An insertion at height $h$ changes the subtree's height by at most 1
locally, stopping rebalancing immediately. A deletion can propagate height changes
all the way to the root.

### Post-deletion rebalancing strategy

```text
AVL-DELETE(T, key)
  z = BST-DELETE(T, key)          // Perform BST deletion; z is the deleted node (or None)
  current = parent_of_deleted     // Start rebalancing from the parent of the deleted node
  while current != None
    UPDATE-HEIGHT(current)        // Recompute height after structural change
    bf = BALANCE-FACTOR(current)
    if |bf| >= 2                  // Imbalance detected
      // Determine which case (LL, RR, LR, RL) and rotate
      // Unlike insertion, the key is NOT available—use bf signs instead
      if bf > 1                   // Left-heavy
        if BALANCE-FACTOR(current.left) >= 0
          ROTATE-RIGHT(T, current)          // LL
          current = current.parent          // Move up after rotation
        else
          ROTATE-LEFT-RIGHT(T, current)     // LR
          current = current.parent          // Move up after rotation
      else if bf < -1             // Right-heavy
        if BALANCE-FACTOR(current.right) <= 0
          ROTATE-LEFT(T, current)           // RR
          current = current.parent          // Move up after rotation
        else
          ROTATE-RIGHT-LEFT(T, current)     // RL
          current = current.parent          // Move up after rotation
    current = current.parent      // Continue to next ancestor
  return z
```

**Critical difference from insertion:** After a rotation in insertion, the rebalancing
stops immediately. In deletion, we must continue up the tree. The rotated subtree may
have a different height, creating imbalances higher up.

### 1.1 Short answer: BST deletion reminder

**Answer 1.1:**
- **0 children (leaf):** Unlink the node from its parent (`parent.left = None` or `parent.right = None`, or `tree.root = None` if it was the root). `transplant(tree, z, None)` does this.
- **1 child:** Splice the node out by connecting its single child directly to its parent via `transplant(tree, z, child)`.
- **2 children:** Find the in-order successor `y` (minimum of `z.right`). If `y` is not `z`'s direct child, splice `y` out of its position first (`transplant(tree, y, y.right)`) and give it `z.right`. Then replace `z` with `y` and give `y` the subtree `z.left`. The successor is used because it is the smallest key larger than `z`, so it can sit where `z` was while keeping `left < y < right`. It also has no left child, so removing it is a 0- or 1-child case.

### 1.2 Short answer: Height change after deletion

**Answer 1.2:**
- **Parent's height:** It can decrease by 1. This happens when the deleted leaf was the parent's only child, or the parent's taller child (going from child height 0 to empty -1). If the other subtree was already at least as tall, the parent's height is unchanged.
- **Grandparent's height:** Yes. If the parent's height drops and the parent was the taller side of the grandparent, the grandparent's height can also drop by 1.
- **Propagation to the root:** Yes. Unlike insertion, where one rotation restores the subtree's original height, a deletion can shrink subtree heights at every level, so imbalances (and rotations) can occur at multiple ancestors all the way up to the root.

---

## Part 2: AVL Deletion Traces

### Example: AVL trees for deletion traces

For the traces below, we use AVL trees built carefully so that deletions trigger imbalances.

### 2.1 Trace: Single rotation after deletion

Start with this AVL tree:
```
      30
     /  \
   20    40
   /
  10
```
(All nodes balanced: 30 has BF=1, 20 has BF=1, others BF=0.)

**Answer 2.1:** Deleting `40` leaves `30` with left child `20` (which has left child `10`) and no right child. `BF(30) = 1 - (-1) = +2` and `BF(20) = 0 - (-1) = +1`, so this is an **LL** imbalance at `30`, fixed with `rotate_right(tree, 30)`. After the rotation the tree is balanced, so rebalancing continues up but finds nothing more to fix (30's old parent is `None`).

Final tree:
```
      20
     /  \
   10    30
```
In-order traversal: `[10, 20, 30]`.

| Step | Action | Tree state | Unbalanced node | BF | Signature | Rotation | Notes |
|---|---|---|---|---|---|---|---|
| 1 | Delete 40 | 40 is removed (leaf) | - | - | - | - | Tree now has 30 root, 20 left, nothing right |
| 2 | Rebalance from 30 | Root 30, left 20 (left 10), no right | 30 | +2 | LL (`BF(20) = +1 >= 0`) | `rotate_right(tree, 30)` | Left-heavy; single right rotation fixes it |
| 3 | After rotation | Root 20, left 10, right 30 | None | 0 (all nodes) | - | - | Final state; in-order `[10, 20, 30]` |

### 2.2 Trace: Double rotation after deletion

Start with this AVL tree:
```
      30
     /  \
   10    40
    \
    20
```
(All nodes balanced: 30 has BF=0, 10 has BF=-1, others BF=0.)

**Answer 2.2:** After deleting `40`, `30` has only a left child `10`, which has right child `20`. `BF(30) = 1 - (-1) = +2` (left-heavy) and `BF(10) = -1 - 0 = -1` (right-heavy), so this is an **LR** case. It needs a **double** rotation: `rotate_left_right(tree, 30)` (left rotation on `10`, then right rotation on `30`).

Final tree:
```
      20
     /  \
   10    30
```
In-order traversal: `[10, 20, 30]`.

| Step | Action | Current node | BF before | Signature | Rotation applied | BF after |
|---|---|---|---|---|---|---|
| 1 | Delete 40 | 30 | +2 | LR (`BF(30) = +2`, `BF(10) = -1`) | `rotate_left_right(tree, 30)` | 0 |
| 2 | Verify final | 20 (root) | 0 | Balanced (`abs(BF) <= 1`) | None | 0 |

### 2.3 Trace: Two-child deletion with rebalancing

Start with this AVL tree:
```
        50
       /  \
      30   70
     / \     \
   20  40    80
   /
  10
```
(All balanced initially.)

**Answer 2.3:**
1. The in-order successor of `30` is `40` (minimum of its right subtree), and it has no children.
2. `40` is a direct child of `30`, so nothing is spliced out first. `40` replaces `30` as the left child of `50` and inherits `30`'s left subtree (`20`, with left child `10`). `40` now has left child `20` and no right child.
3. Rebalancing starts at `40` (the successor's direct-child case starts at `y` itself).
4. `BF(40) = 1 - (-1) = +2` and `BF(20) = +1 >= 0`, so this is **LL**: `rotate_right(tree, 40)`. `20` becomes the root of that subtree with left `10` and right `40`.
5. Moving up to `50`: its left subtree (`20`) has height 1 and its right subtree (`70`, with right child `80`) has height 1, so `BF(50) = 0`. No more imbalances.

Final tree:
```
        50
       /  \
     20    70
    /  \     \
  10   40    80
```
Final in-order traversal: `[10, 20, 40, 50, 70, 80]`.

| Step | Current node | BF | Imbalanced? | Violation | Rotation applied |
|---|---|---|---|---|---|
| 1 | 40 (after replacing 30) | +2 | Yes | LL (`BF(20) = +1`) | `rotate_right(tree, 40)` |
| 2 | 50 | 0 | No | None | None |

---

## Part 3: Implementation

Open `avl_practice.py` and implement the deletion function:

### 3.1 Implement AVL deletion

**Done 3.1:** `avl_delete(tree, key)` is implemented in `avl_practice.py`.
- It records the rebalancing start point for each BST case: the parent of `z` for 0/1 children; for 2 children, the successor's old parent (or the successor `y` itself if it was `z`'s direct child).
- It then walks `current = current.parent` all the way to the root, updating heights and applying LL, RR, LR or RL rotations by the signs of the balance factors.
- It does not stop after the first rotation.
- It returns the deleted node, or `None` if the key is not found.

`python3 lab_checks.py` passes all 27 checks. I also fuzz-tested it on 3,000 random AVL trees, deleting every key in random order and checking heights, parent pointers and balance after each deletion, with 0 failures.

The skeleton is provided. Complete the rebalancing loop to:
1. Identify the parent of the deleted node to start rebalancing from.
2. Walk up from that node to the root, checking and fixing each ancestor.
3. Return the deleted node (or `None` if key not found).

Your implementation must:
- Correctly identify the rebalancing start point for all three BST deletion cases.
- Update heights and balance factors as you walk up.
- Recognize and apply the correct rotation for each violation signature (LL, RR, LR, RL).
- **Continue rebalancing at every ancestor** (unlike insertion, which stops after one rotation).

Provided helpers (already implemented):
- `transplant(tree, u, v)` - updates tree pointers
- `tree_minimum(node)` - finds minimum in subtree
- `tree_search(node, key)` - searches for key
- `balance_factor(node)` - returns BF
- `rotate_left(tree, node)`, `rotate_right(tree, node)` - single rotations
- `rotate_left_right(tree, node)`, `rotate_right_left(tree, node)` - double rotations
- `update_height(node)` - recalculates node's height

```bash
python3 avl_practice.py
```

---

## Part 4: Insertion vs. Deletion Comparison

Once deletion is working, the test suite runs a profiling experiment:
insert and delete 1000 random keys into an AVL tree,
measuring the number of rotations triggered by each operation.

### 4.1 Short answer: Why is deletion costlier?

**Answer 4.1:**
1. Insertion increases a subtree's height by at most 1, and one (single or double) rotation at the lowest unbalanced ancestor restores that subtree to its pre-insertion height, so no ancestor above sees a change. Deletion can shrink a subtree's height, and the rotation that fixes an imbalance does not always restore the old height: it does only when the heavy child is balanced (`BF = 0`), and otherwise the rotated subtree ends up one shorter than before. That shrink propagates to the parent, which may then become unbalanced and need its own rotation, and so on up the path.
2. A rotation at the first unbalanced ancestor after an insertion returns that subtree to exactly its height before the insertion. With no net height change, every ancestor above remains balanced and the loop can stop.
3. No. The root has no parent (`current.parent is None`), so once the loop has processed the root it terminates. The whole tree has been checked at that point.

### 4.2 Short answer: Real-world implications

**Answer 4.2:**
1. **Deletions** are expected to be slower. Both are `O(log n)` in time, but a deletion can need up to `O(log n)` rotations (one per ancestor in the worst case), while an insertion needs at most one rebalancing step.
2. A **Red-Black tree** is a better fit when deletions are frequent: it needs only `O(1)` rotations per deletion (versus up to `O(log n)` in an AVL tree), at the cost of a slightly looser height bound.

---

## Final check

Run the practice file from within the `lab5/` directory:

```bash
python3 avl_practice.py
```

- Any unfinished function reports `[TODO]`.
- Any logic error or failed assertion reports `[FAIL]`.
- Any fully working function reports `[PASS]`.

The practice file exits with a nonzero exit code if any check is unfinished or
failing. When all checks pass, the command returns exit code `0`.

The profiling output compares insertion vs. deletion rotation counts on random keys
and provides empirical evidence of why deletion is costlier.