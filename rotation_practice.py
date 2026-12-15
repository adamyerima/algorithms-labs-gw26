"""Parts 3-4: AVL balance factor, rotations, and AVL insertion.

Node structure, tree container, and height maintenance helpers are provided.
"""


class Node:
  """Binary Search Tree node with parent pointer and height attribute."""

  def __init__(self, key, parent=None):
    self.key = key
    self.parent = parent
    self.left = None
    self.right = None
    self.height = 0

  def __repr__(self):
    return "Node(" + str(self.key) + ")"


class BinarySearchTree:
  """Container holding the root pointer of a Binary Search Tree."""

  def __init__(self):
    self.root = None

  def print_tree(self):
    """Print the full tree with child labels, heights, balance factors, and parents."""
    if self.root is None:
      print("(empty tree)")
      return

    seen = set()

    def node_summary(node):
      left_height = -1 if node.left is None else node.left.height
      right_height = -1 if node.right is None else node.right.height
      bf = left_height - right_height
      parent_key = "None" if node.parent is None else str(node.parent.key)
      return (
        str(node.key)
        + " [height=" + str(node.height)
        + ", bf=" + str(bf)
        + ", parent=" + parent_key + "]"
      )

    def print_children(node, prefix):
      if node.left is None and node.right is None:
        return

      children = [("L", node.left), ("R", node.right)]
      for index, (direction, child) in enumerate(children):
        is_last = index == len(children) - 1
        connector = "└── " if is_last else "├── "
        child_prefix = prefix + ("    " if is_last else "│   ")

        if child is None:
          print(prefix + connector + direction + ": None")
        elif id(child) in seen:
          print(prefix + connector + direction + ": " + node_summary(child) + " [cycle or repeated reference]")
        else:
          seen.add(id(child))
          print(prefix + connector + direction + ": " + node_summary(child))
          print_children(child, child_prefix)

    seen.add(id(self.root))
    print(node_summary(self.root))
    print_children(self.root, "")


def get_height(node):
  """Provided: return height of node (-1 for None, 0 for leaf)."""
  if node is None:
    return -1
  return node.height


def update_height(node):
  """Provided: recalculate node's height based on its left and right children."""
  if node is not None:
    node.height = 1 + max(get_height(node.left), get_height(node.right))


def balance_factor(node):
  """Calculate balance factor: height(node.left) - height(node.right).

  Return 0 if node is None.
  """
  if node is None:
    return 0
  return get_height(node.left) - get_height(node.right)


def rotate_left(tree, x):
  """Perform a single left rotation around node x."""
  y = x.right
  parent = x.parent
  middle_subtree = y.left

  # Move y into x's old position.
  y.parent = parent
  if parent is None:
    tree.root = y
  elif x is parent.left:
    parent.left = y
  else:
    parent.right = y

  # Move y's old left subtree to x's right side.
  x.right = middle_subtree
  if middle_subtree is not None:
    middle_subtree.parent = x

  # Put x below y.
  y.left = x
  x.parent = y

  update_height(x)
  update_height(y)
  return y


def rotate_right(tree, y):
  """Perform a single right rotation around node y."""
  x = y.left
  parent = y.parent
  middle_subtree = x.right

  # Move x into y's old position.
  x.parent = parent
  if parent is None:
    tree.root = x
  elif y is parent.left:
    parent.left = x
  else:
    parent.right = x

  # Move x's old right subtree to y's left side.
  y.left = middle_subtree
  if middle_subtree is not None:
    middle_subtree.parent = y

  # Put y below x.
  x.right = y
  y.parent = x

  update_height(y)
  update_height(x)
  return x


def rotate_left_right(tree, z):
  """Perform a double Left-Right (LR) rotation around node z."""
  rotate_left(tree, z.left)
  return rotate_right(tree, z)


def rotate_right_left(tree, z):
  """Perform a double Right-Left (RL) rotation around node z."""
  rotate_right(tree, z.right)
  return rotate_left(tree, z)


def avl_insert_iterative(tree, key):
  """Insert a key iteratively, restore AVL balance, and return its Node."""
  parent = None
  current = tree.root

  # First perform ordinary BST insertion.
  while current is not None:
    parent = current
    if key < current.key:
      current = current.left
    elif key > current.key:
      current = current.right
    else:
      return current

  inserted = Node(key, parent=parent)
  if parent is None:
    tree.root = inserted
  elif key < parent.key:
    parent.left = inserted
  else:
    parent.right = inserted

  # Walk upward from the inserted node's parent.
  current = inserted.parent
  while current is not None:
    update_height(current)
    bf = balance_factor(current)

    if bf > 1:
      if key < current.left.key:
        rotate_right(tree, current)       # LL
      else:
        rotate_left_right(tree, current)  # LR
      break

    if bf < -1:
      if key > current.right.key:
        rotate_left(tree, current)        # RR
      else:
        rotate_right_left(tree, current)  # RL
      break

    current = current.parent

  return inserted


def avl_insert_recursive(tree, key):
  """Insert a key recursively, restore AVL balance, and return its Node."""
  inserted = None

  def insert_subtree(node, parent):
    nonlocal inserted

    if node is None:
      inserted = Node(key, parent=parent)
      return inserted

    if key < node.key:
      node.left = insert_subtree(node.left, node)
    elif key > node.key:
      node.right = insert_subtree(node.right, node)
    else:
      inserted = node
      return node

    update_height(node)
    bf = balance_factor(node)

    if bf > 1:
      if key < node.left.key:
        rotate_right(tree, node)          # LL
      else:
        rotate_left_right(tree, node)     # LR
      return node.parent

    if bf < -1:
      if key > node.right.key:
        rotate_left(tree, node)           # RR
      else:
        rotate_right_left(tree, node)     # RL
      return node.parent

    return node

  tree.root = insert_subtree(tree.root, None)
  if tree.root is not None:
    tree.root.parent = None
  return inserted


if __name__ == "__main__":
  from lab_checks import check_rotations
  raise SystemExit(
    check_rotations(
      balance_factor,
      rotate_left,
      rotate_right,
      rotate_left_right,
      rotate_right_left,
      avl_insert_iterative,
      avl_insert_recursive
    )
  )
