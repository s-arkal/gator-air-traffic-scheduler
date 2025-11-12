class MinPriorityQueue:
    """
    Min Priority Queue implementation using a binary heap. This data structure is
    used to implement the Runway Pool and Timetable. Stores items as (key, payload) tuples.
    """

    def __init__(self):
        self.heap = []
        self.handles = {}

    def is_empty(self):
        return len(self.heap) == 0

    # --- Public Methods ---

    def push(self, key, payload):
        """
        Adds an item to the priority queue.
        Time complexity: O(log n)
        """
        if payload in self.handles:
            raise ValueError(f"Payload {payload} already exists in heap.")

        # 1. Create the item tuple
        item = (key, payload)

        # 2. Add the new item to the end of the list
        self.heap.append(item)
        index = len(self.heap) - 1

        # 3. Store its handle (index)
        self.handles[payload] = index

        # 4. Bubble it up to its correct position
        self._bubble_up(index)

    def pop(self):
        """
        Removes and returns the smallest item (key, payload) from the queue.
        Time complexity: O(log n)
        """
        if self.is_empty():
            raise IndexError("pop from an empty priority queue")

        # 1. Store the root (min item) to return later
        min_item = self.heap[0]
        min_payload = min_item[1]

        # 2. Handle the easy cases
        if len(self.heap) == 1:
            self.heap.pop()
        else:
            # 3. Move the *last* item in the heap to the root
            last_item = self.heap.pop()
            self.heap[0] = last_item

            # 4. Update the handle for the item we just moved
            self.handles[last_item[1]] = 0

            # 5. Bubble the new root down to its correct position
            self._bubble_down(0)

        # 6. Remove the handle of the popped item
        del self.handles[min_payload]

        return min_item

    def peek(self):
        """
        Returns the smallest item (key, payload) without removing it.
        Time complexity: O(1)
        """
        if self.is_empty():
            raise IndexError("peek from an empty priority queue")
        return self.heap[0]

    # --- Private ("Internal") Helper Methods ---

    def _swap(self, i, j):
        """Swaps two elements and *updates their handles*."""
        item_i = self.heap[i]
        item_j = self.heap[j]

        self.heap[i], self.heap[j] = item_j, item_i

        # Update the handles dictionary to point to the new indices
        self.handles[item_i[1]] = j
        self.handles[item_j[1]] = i

    def _bubble_up(self, index):
        """
        Moves an item UP the heap to restore the heap property.
        Used after a push.
        """
        parent_index = (index - 1) // 2

        # Keep bubbling up as long as we are not at the root (index > 0)
        # and the current item's *key* is smaller than its parent's *key*.
        # Key is at index 0
        while index > 0 and self.heap[index][0] < self.heap[parent_index][0]:
            # Swap the item with its parent
            self._swap(index, parent_index)
            # Move up to the parent's index
            index = parent_index
            parent_index = (index - 1) // 2

    def _bubble_down(self, index):
        """
        Moves an item DOWN the heap to restore the heap property.
        Used after a pop.
        """
        size = len(self.heap)
        while True:
            left_child_index = (2 * index) + 1
            right_child_index = (2 * index) + 2
            smallest_index = index  # Assume current node is smallest

            # Check if left child exists and is smaller (compare keys)
            if (
                left_child_index < size
                and self.heap[left_child_index][0] < self.heap[smallest_index][0]
            ):
                smallest_index = left_child_index

            # Check if right child exists and is smaller *than the new smallest*
            if (
                right_child_index < size
                and self.heap[right_child_index][0] < self.heap[smallest_index][0]
            ):
                smallest_index = right_child_index

            # If the smallest child is still the current node, we are done
            if smallest_index == index:
                break

            # Otherwise, swap with the smallest child and continue down
            self._swap(index, smallest_index)
            index = smallest_index

    def erase(self, payload):
        """
        Removes an item by its unique payload in O(log n).
        This is required for the Timetable.
        """
        if payload not in self.handles:
            raise KeyError(f"Payload {payload} not in heap")

        index = self.handles[payload]
        size = len(self.heap)

        if index == size - 1:
            # It's the last item, just pop it
            self.heap.pop()
            del self.handles[payload]
            return

        # Swap with the last item
        self._swap(index, size - 1)
        self.heap.pop()  # Remove the item (which is now at the end)
        del self.handles[payload]  # Remove its handle

        # Now, fix the heap property for the item we swapped *into* 'index'
        item = self.heap[index]
        parent_index = (index - 1) // 2

        if index > 0 and item[0] < self.heap[parent_index][0]:
            self._bubble_up(index)
        else:
            self._bubble_down(index)


# --- Max Pairing Heap (Unchanged) ---


class PairingNode:
    """
    This is the "handle" for an item in the MaxPairingHeap.
    You will store a reference to this object in your
    'Handles' and 'Active Flights' hash tables.
    """

    def __init__(self, key, payload):
        self.key = key  # The key (e.g., the priority tuple)
        self.payload = payload  # The data (e.g., the flightID or Flight object)
        self.child = None  # Pointer to the first (leftmost) child
        self.next_sibling = None  # Pointer to the next sibling (to the right)
        self.prev = None  # Pointer to the previous sibling (left) or parent

    def __repr__(self):
        """Helper for debugging."""
        return f"Node(key={self.key}, payload={self.payload})"


class MaxPairingHeap:
    """
    An efficient, from-scratch implementation of a Max Pairing Heap.

    It uses the "two-pass scheme" for the pop operation as required
    by the project.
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
        The fundamental operation: merges two heap nodes and their
        subtrees, returning the new root.
        """
        if node_a is None:
            return node_b
        if node_b is None:
            return node_a

        # Ensure node_a is the one with the greater key
        if node_a.key < node_b.key:
            node_a, node_b = node_b, node_a

        # --- Link node_b as the new first child of node_a ---

        # 1. Point node_b to the old first child
        node_b.next_sibling = node_a.child

        # 2. Point node_b's prev to its new parent (node_a)
        node_b.prev = node_a

        # 3. If an old first child existed, link its prev back to node_b
        if node_a.child is not None:
            node_a.child.prev = node_b

        # 4. Set node_a's child to the new first child (node_b)
        node_a.child = node_b

        # A root node has no parent or siblings
        node_a.next_sibling = None
        node_a.prev = None

        return node_a

    def push(self, key, payload):
        """
        Adds a new item to the heap.
        Returns the node "handle" for future operations.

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
            raise IndexError("peek from an empty heap")
        return self.root.key, self.root.payload

    def pop(self):
        """
        Removes and returns the payload of the max item.
        Uses the two-pass merging scheme.

        """
        if self.is_empty():
            raise IndexError("pop from an empty heap")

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
        The "two-pass scheme" helper for the pop operation.

        """
        if first_sibling is None or first_sibling.next_sibling is None:
            # 0 or 1 child, no merging needed
            if first_sibling:
                first_sibling.prev = None
                first_sibling.next_sibling = None
            return first_sibling

        # --- Pass 1: Left-to-right pairwise merging ---
        merged_pairs = []
        current = first_sibling

        while current is not None and current.next_sibling is not None:
            # Get the pair
            a = current
            b = a.next_sibling

            # Find the start of the *next* pair
            next_current = b.next_sibling

            # Merge the pair and add to our list
            merged_pairs.append(self._merge(a, b))

            # Move to the next pair
            current = next_current

        # If there was an odd number of siblings, add the last one
        if current is not None:
            current.prev = None
            current.next_sibling = None
            merged_pairs.append(current)

        # --- Pass 2: Right-to-left merge of the pairs ---
        new_root = merged_pairs.pop()
        while merged_pairs:
            next_tree = merged_pairs.pop()
            new_root = self._merge(new_root, next_tree)

        return new_root

    def _cut_node(self, node):
        """
        Helper: Cuts a node from its parent and sibling list.
        """
        if node.prev.child == node:
            # This node was the *first* child
            node.prev.child = node.next_sibling
        else:
            # This node was a middle or last child
            node.prev.next_sibling = node.next_sibling

        if node.next_sibling is not None:
            # Link the next sibling back to the previous one
            node.next_sibling.prev = node.prev

        # Clean the node's pointers
        node.prev = None
        node.next_sibling = None

    def increase_key(self, node_handle, new_key):
        """
        Updates a node's key to a new, *larger* value.

        """
        if new_key < node_handle.key:
            raise ValueError("New key must be greater than or equal to old key")

        node_handle.key = new_key

        if node_handle == self.root:
            return  # Root's key increased, heap property is maintained

        # Cut the node from its parent
        self._cut_node(node_handle)

        # Merge the node (and its subtree) back with the root
        self.root = self._merge(self.root, node_handle)

    def erase(self, node_handle):
        """
        Removes an arbitrary node from the heap given its handle.

        """
        if node_handle == self.root:
            return self.pop()

        # Cut the node from its parent/siblings
        self._cut_node(node_handle)

        # Get the root of the node's children
        first_child = node_handle.child
        merged_children = None

        if first_child is not None:
            # Merge the children into a single new heap
            merged_children = self._merge_siblings_two_pass(first_child)

        # Merge the main heap with the children's heap
        self.root = self._merge(self.root, merged_children)

        self.count -= 1
        return node_handle.payload
