class MinPriorityQueue:
    """
    Min Priority Queue implementation using a binary heap. This data structure will
    be used to implement the Runway Pool and timetable. Stores items as (key, payload) tuples.
    """

    def __init__(self):
        self.heap = []
        self.handles = {}

    def is_empty(self):
        return len(self.heap) == 0

    # Heap operations are defined below

    def push(self, key, payload):
        """
        Adds an item to the priority queue.
        """

        if payload in self.handles:
            raise ValueError("Payload already exists in the queue")

        # Add the new item to the end of the list
        self.heap.append((key, payload))

        # Bubble up to its correct position
        self._bubble_up(len(self.heap) - 1)

        # Update the handles dictionary
        self.handles[payload] = len(self.heap) - 1

    def pop(self):
        """
        Removes and returns the smallest item from the queue.
        """
        if self.is_empty():
            raise IndexError("Can't pop from an empty priority queue")

        min_item = self.heap[0]
        min_payload = min_item[1]

        # If len is 1
        if len(self.heap) == 1:
            return self.heap.pop()
        else:
            # Move last item in the heap to root
            last_item = self.heap.pop()
            self.heap[0] = last_item

            # Bubble the new root down
            self._bubble_down(0)

            # Update the handle for the moved item
            self.handles[last_item[1]] = 0

        del self.handles[min_payload]

        return min_item

    def peek(self):
        """
        Allows for peeking at the smallest item without removal.
        """
        if self.is_empty():
            raise IndexError("Can't peek from an empty priority queue")
        return self.heap[0]

    # Helper operations for the priority queue

    def _swap(self, i, j):
        """Swaps two elements"""
        item_i = self.heap[i]
        item_j = self.heap[j]

        self.heap[i], self.heap[j] = item_j, item_i

        # Update the handles dictionary
        self.handles[item_i[1]] = j
        self.handles[item_j[1]] = i

    def _bubble_up(self, index):
        """
        Bubbles an item up the heap to maintain heap property, after a push operation.
        """
        parent_index = (index - 1) // 2

        # We keep bubbling up as long as we have not reached the root and the current item
        # is smaller than the parent.

        while index > 0 and self.heap[index] < self.heap[parent_index]:
            # Swap the item with the parent
            self._swap(index, parent_index)
            # Move up to the parent's index
            index = parent_index
            parent_index = (index - 1) // 2

    def _bubble_down(self, index):
        """
        Bubbles an item down the heap to maintain heap property, after a pop operation.
        """
        while True:
            left_child_index = (2 * index) + 1
            right_child_index = (2 * index) + 2
            smallest_child_index = index

            # Check if left child 1. exists and 2. is smaller than the current node
            if (
                left_child_index < len(self.heap)
                and self.heap[left_child_index][0] < self.heap[smallest_child_index][0]
            ):
                smallest_child_index = left_child_index

            # Check if right child 1. exists and 2. is smaller than the new smallest child
            if (
                right_child_index < len(self.heap)
                and self.heap[right_child_index][0] < self.heap[smallest_child_index][0]
            ):
                smallest_child_index = right_child_index

            # If the smallest child is still the current node
            if smallest_child_index == index:
                break

            # Else, swap with the smallest child and continue
            self._swap(index, smallest_child_index)
            index = smallest_child_index

    def erase(self, payload):
        """
        Removes an item by its unique payload.
        """
        if payload not in self.handles:
            raise KeyError("Payload not in heap")

        index = self.handles[payload]
        size = len(self.heap)

        if index == size - 1:
            # Just pop if last item
            self.heap.pop()
            del self.handles[payload]
            return

        # Otherwise, swap with the last item
        self._swap(index, size - 1)
        self.heap.pop()
        del self.handles[payload]

        # Fix the heap property
        item_key = self.heap[index][0]
        parent_index = (index - 1) // 2

        if index > 0 and item_key < self.heap[parent_index][0]:
            self._bubble_up(index)
        else:
            self._bubble_down(index)


class PairingNode:
    """
    Pairing node definition for the Max Pairing Heap.
    """

    def __init__(self, key, payload):
        self.key = key
        self.payload = payload
        self.child = None
        self.next_sibling = None
        self.prev = None

    def __repr__(self):
        """Helper for debugging."""
        return f"Node(key={self.key}, payload={self.payload})"


class MaxPairingHeap:
    """
    Implementation of a Max Pairing Heap with two-pass scheme for pop operation.
    """

    def __init__(self):
        self.root = None
        self.count = 0

    def __len__(self):
        return self.count

    def is_empty(self):
        return self.root is None

    def _merge(self, node_a, node_b):
        """
        Merge two nodes and their subtrees, and return the new root. Greater key is the new root.
        """
        if node_a is None:
            return node_b
        if node_b is None:
            return node_a

        # Ensure node A is the one with the greater key
        if node_a.key < node_b.key:
            node_a, node_b = node_b, node_a

        # Point node B to the old first child of node A
        node_b.next_sibling = node_a.child

        # Point node B's prev to its new parent (node A)
        node_b.prev = node_a

        # If an older first child was present, link its prev back to node B
        if node_a.child is not None:
            node_a.child.prev = node_b

        # Set node A's child to the new first child (node B)
        node_a.child = node_b

        # Root node cannot have a parent or siblings
        node_a.next_sibling = None
        node_a.prev = None

        return node_a

    def push(self, key, payload):
        """
        Adds a new item to the heap.
        """
        new_node = PairingNode(key, payload)
        self.root = self._merge(self.root, new_node)
        self.count += 1
        return new_node

    def peek(self):
        """
        Returns the key and payload of the max item without removing it.
        """
        if self.is_empty():
            raise IndexError("Can't peek from an empty heap")
        return self.root.key, self.root.payload

    def pop(self):
        """
        Removes and returns the payload of the max item and uses two pass merging.

        """
        if self.is_empty():
            raise IndexError("Can't pop from an empty heap")

        max_node = self.root
        max_payload = max_node.payload
        first_child = max_node.child

        self.count -= 1

        if first_child is None:
            self.root = None
        else:
            self.root = self._merge_siblings_two_pass(first_child)

        return max_payload

    def _merge_siblings_two_pass(self, first_sibling):
        """
        Two-pass merging scheme for the pop operation.
        """
        if first_sibling is None or first_sibling.next_sibling is None:
            if first_sibling:
                first_sibling.prev = None
                first_sibling.next_sibling = None
            return first_sibling

        # Left to right pairwise merging
        merged_pairs = []
        current = first_sibling

        while current is not None and current.next_sibling is not None:
            # Get the pair
            a = current
            b = a.next_sibling

            # Find the start of next pair
            next_current = b.next_sibling

            # Merge the pair and back to list
            merged_pairs.append(self._merge(a, b))

            # Go to the next pair
            current = next_current

        # If there was an odd number of siblings, merge the last one also
        if current is not None:
            current.prev = None
            current.next_sibling = None
            merged_pairs.append(current)

        # Right to left pairwise merging
        new_root = merged_pairs.pop()
        while merged_pairs:
            next_tree = merged_pairs.pop()
            new_root = self._merge(new_root, next_tree)

        return new_root

    def _cut_node(self, node):
        """
        Cuts a node from its parent and sibling list.
        """
        if node.prev.child == node:
            # This node was the first child
            node.prev.child = node.next_sibling
        else:
            # This node was the middle or last child among the siblings
            node.prev.next_sibling = node.next_sibling

        if node.next_sibling is not None:
            # Link the next sibling back to the previous one
            node.next_sibling.prev = node.prev

        node.prev = None
        node.next_sibling = None

    def increase_key(self, node_handle, new_key):
        """
        Arbitrarily increases a node's key to a new larger value.
        """
        if new_key < node_handle.key:
            raise ValueError("New key must be greater than or equal to old key")

        node_handle.key = new_key

        if node_handle == self.root:
            return

        # Cut the node from its parent
        self._cut_node(node_handle)

        # Merge the node (and its subtree) back with the root
        self.root = self._merge(self.root, node_handle)

    def erase(self, node_handle):
        """
        Arbitrary removal of a node from the heap given its handle.
        """
        if node_handle == self.root:
            return self.pop()

        # Cut the node from its parents and siblings
        self._cut_node(node_handle)

        # Get the root of the node's children
        first_child = node_handle.child
        merged_children = None

        if first_child is not None:
            # Merge the children into a new heap
            merged_children = self._merge_siblings_two_pass(first_child)

        self.root = self._merge(self.root, merged_children)

        self.count -= 1
        return node_handle.payload
