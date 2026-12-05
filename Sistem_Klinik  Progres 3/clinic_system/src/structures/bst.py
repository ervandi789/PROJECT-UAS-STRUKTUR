"""Binary Search Tree (BST) untuk indeks pasien berdasarkan ID Pasien."""


class _Node:
    __slots__ = ("key", "value", "left", "right")

    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.left = None
        self.right = None


class BinarySearchTree:
    """BST tanpa balancing otomatis; operasi dasar O(h), traversal iteratif."""

    def __init__(self):
        self.root = None
        self.size = 0

    def insert(self, key, value):
        key = str(key).strip().upper()
        if not key:
            raise ValueError("Key BST tidak boleh kosong.")
        if self.root is None:
            self.root = _Node(key, value)
            self.size = 1
            return True
        node = self.root
        while True:
            if key == node.key:
                return False
            side = "left" if key < node.key else "right"
            child = getattr(node, side)
            if child is None:
                setattr(node, side, _Node(key, value))
                self.size += 1
                return True
            node = child

    def search(self, key):
        key = str(key).strip().upper()
        node = self.root
        while node is not None:
            if key == node.key:
                return node.value
            node = node.left if key < node.key else node.right
        return None

    def delete(self, key):
        key = str(key).strip().upper()
        parent = None
        node = self.root
        while node is not None and node.key != key:
            parent = node
            node = node.left if key < node.key else node.right
        if node is None:
            return None
        removed = node.value
        if node.left is not None and node.right is not None:
            successor_parent = node
            successor = node.right
            while successor.left is not None:
                successor_parent = successor
                successor = successor.left
            node.key, node.value = successor.key, successor.value
            if successor_parent.left is successor:
                successor_parent.left = successor.right
            else:
                successor_parent.right = successor.right
        else:
            child = node.left if node.left is not None else node.right
            if parent is None:
                self.root = child
            elif parent.left is node:
                parent.left = child
            else:
                parent.right = child
        self.size -= 1
        return removed

    def _walk(self, order):
        """Preorder/inorder/postorder tanpa rekursi agar aman untuk pohon miring."""
        result = []
        if self.root is None:
            return result
        if order == "pre":
            stack = [self.root]
            while stack:
                node = stack.pop()
                result.append(node.key)
                if node.right is not None:
                    stack.append(node.right)
                if node.left is not None:
                    stack.append(node.left)
        elif order == "in":
            stack, node = [], self.root
            while stack or node is not None:
                while node is not None:
                    stack.append(node)
                    node = node.left
                node = stack.pop()
                result.append(node.key)
                node = node.right
        elif order == "post":
            stack = [(self.root, False)]
            while stack:
                node, visited = stack.pop()
                if visited:
                    result.append(node.key)
                else:
                    stack.append((node, True))
                    if node.right is not None:
                        stack.append((node.right, False))
                    if node.left is not None:
                        stack.append((node.left, False))
        else:
            raise ValueError("Urutan traversal tidak dikenal.")
        return result

    def preorder(self):
        return self._walk("pre")

    def inorder(self):
        return self._walk("in")

    def postorder(self):
        return self._walk("post")

    def height(self):
        if self.root is None:
            return 0
        stack = [(self.root, 1)]
        maximum = 0
        while stack:
            node, level = stack.pop()
            maximum = max(maximum, level)
            if node.left:
                stack.append((node.left, level + 1))
            if node.right:
                stack.append((node.right, level + 1))
        return maximum

    def tree_lines(self):
        """Gambar ASCII pohon secara iteratif agar tidak terkena batas rekursi."""
        if self.root is None:
            return ["(BST kosong)"]
        lines = []
        stack = [(self.root, "", True, 0)]
        while stack:
            node, prefix, is_left, state = stack.pop()
            if node is None:
                continue
            if state == 1:
                lines.append(prefix + ("└── " if is_left else "┌── ") + node.key)
                continue
            if node.left is not None:
                stack.append((node.left, prefix + ("    " if is_left else "│   "), True, 0))
            stack.append((node, prefix, is_left, 1))
            if node.right is not None:
                stack.append((node.right, prefix + ("│   " if is_left else "    "), False, 0))
        return lines

    def __len__(self):
        return self.size
