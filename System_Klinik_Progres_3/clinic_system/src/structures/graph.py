"""Graph ruang pelayanan berbasis adjacency list.

Graph utama adalah tak berarah dan tidak berbobot. BFS menggunakan Queue
buatan sendiri, sedangkan DFS menggunakan Stack buatan sendiri (iteratif).
"""
from src.structures.queue_ds import Queue
from src.structures.stack import Stack


class RoomGraph:
    def __init__(self):
        self.adj = {}

    def add_vertex(self, vertex):
        key = str(vertex).strip().upper()
        if not key:
            raise ValueError("ID simpul tidak boleh kosong.")
        self.adj.setdefault(key, [])
        return key

    def add_edge(self, room_a, room_b):
        a = self.add_vertex(room_a)
        b = self.add_vertex(room_b)
        if a == b:
            raise ValueError("Ruang tidak dapat dihubungkan ke dirinya sendiri.")
        if b not in self.adj[a]:
            self.adj[a].append(b)
        if a not in self.adj[b]:
            self.adj[b].append(a)

    def remove_edge(self, room_a, room_b):
        a, b = str(room_a).strip().upper(), str(room_b).strip().upper()
        if a not in self.adj or b not in self.adj:
            return False
        removed = False
        if b in self.adj[a]:
            self.adj[a].remove(b)
            removed = True
        if a in self.adj[b]:
            self.adj[b].remove(a)
            removed = True
        return removed

    def remove_vertex(self, vertex):
        key = str(vertex).strip().upper()
        if key not in self.adj:
            return False
        del self.adj[key]
        for neighbors in self.adj.values():
            if key in neighbors:
                neighbors.remove(key)
        return True

    def bfs(self, start):
        """Traversal breadth-first menggunakan Queue buatan sendiri. O(V+E)."""
        start = str(start).strip().upper()
        if start not in self.adj:
            return []
        visited = {start}
        queue = Queue()
        queue.enqueue(start)
        order = []
        while not queue.is_empty():
            vertex = queue.dequeue()
            order.append(vertex)
            for neighbor in self.adj[vertex]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.enqueue(neighbor)
        return order

    def dfs(self, start):
        """Traversal depth-first iteratif menggunakan Stack buatan sendiri."""
        start = str(start).strip().upper()
        if start not in self.adj:
            return []
        visited = set()
        stack = Stack()
        stack.push(start)
        order = []
        while not stack.is_empty():
            vertex = stack.pop()
            if vertex in visited:
                continue
            visited.add(vertex)
            order.append(vertex)
            # Dibalik agar urutan kunjungan tetap mengikuti urutan adjacency list.
            for neighbor in reversed(self.adj[vertex]):
                if neighbor not in visited:
                    stack.push(neighbor)
        return order

    def reachable(self, start):
        """Mengembalikan semua ruang yang bisa dicapai, tidak termasuk titik awal."""
        order = self.bfs(start)
        return order[1:] if order else []

    def shortest_path(self, start, destination):
        """Rute terpendek (jumlah sisi minimum) dengan BFS; [] jika tidak ada."""
        start = str(start).strip().upper()
        destination = str(destination).strip().upper()
        if start not in self.adj or destination not in self.adj:
            return []
        queue = Queue()
        queue.enqueue(start)
        parent = {start: None}
        while not queue.is_empty():
            vertex = queue.dequeue()
            if vertex == destination:
                break
            for neighbor in self.adj[vertex]:
                if neighbor not in parent:
                    parent[neighbor] = vertex
                    queue.enqueue(neighbor)
        if destination not in parent:
            return []
        path = []
        current = destination
        while current is not None:
            path.append(current)
            current = parent[current]
        return list(reversed(path))
