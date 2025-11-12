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

    # MinPriorityQueue operations are defined below

    def push(self, key, payload):
        """
        Adds an item to the priority queue.
        """
        if payload in self.handles:
            raise ValueError(f"Payload {payload} already exists in heap.")

        # Create the item tuple
        item = (key, payload)

        # Add the new item to the end of the list
        self.heap.append(item)
        index = len(self.heap) - 1

        # Store its handle (index)
        self.handles[payload] = index

        # Bubble it up to its position
        self._bubble_up(index)

    def pop(self):
        """
        Removes and returns the smallest item out from the queue.
        """
        if self.is_empty():
            raise IndexError("Cannot pop from an empty priority queue")

        # Store the root (min item) to return later
        min_item = self.heap[0]
        min_payload = min_item[1]

        # Obvious case
        if len(self.heap) == 1:
            self.heap.pop()
        else:
            # Move last item in the heap to the root
            last_item = self.heap.pop()
            self.heap[0] = last_item

            # Update the handle for the item
            self.handles[last_item[1]] = 0

            # Bubble root down to its correct position
            self._bubble_down(0)

        # Remove handle of popped item
        del self.handles[min_payload]

        return min_item

    def peek(self):
        """
        Just returns the smallest item without removing it.
        """
        if self.is_empty():
            raise IndexError("Cannot peek from an empty priority queue")
        return self.heap[0]

    # Helper Methods

    def _swap(self, i, j):
        """Swaps any two elements, updates their handles."""
        item_i = self.heap[i]
        item_j = self.heap[j]

        self.heap[i], self.heap[j] = item_j, item_i

        self.handles[item_i[1]] = j
        self.handles[item_j[1]] = i

    def _bubble_up(self, index):
        """
        Bubbles an item up the heap to restore the heap property.
        Used after a push.
        """
        parent_index = (index - 1) // 2

        # Keep moving up as long as we are not at root and the current item's key is smaller than its parent's key.
        while index > 0 and self.heap[index][0] < self.heap[parent_index][0]:
            self._swap(index, parent_index)
            index = parent_index
            parent_index = (index - 1) // 2

    def _bubble_down(self, index):
        """
        Moves an item down the heap to restore the heap property.
        Used after a pop.
        """
        size = len(self.heap)
        while True:
            left_child_index = (2 * index) + 1
            right_child_index = (2 * index) + 2
            smallest_index = index

            # Check if left child exists and if it is smaller than the current node
            if (
                left_child_index < size
                and self.heap[left_child_index][0] < self.heap[smallest_index][0]
            ):
                smallest_index = left_child_index

            # Check if the right child exists and if it is smaller than the current node
            if (
                right_child_index < size
                and self.heap[right_child_index][0] < self.heap[smallest_index][0]
            ):
                smallest_index = right_child_index

            # If the current node is smaller than both children
            if smallest_index == index:
                break

            # Otherwise, swap with the smallest child and continue down
            self._swap(index, smallest_index)
            index = smallest_index

    def erase(self, payload):
        """
        Removes an item by its payload.
        """
        if payload not in self.handles:
            raise KeyError(f"Payload {payload} not in heap")

        index = self.handles[payload]
        size = len(self.heap)

        if index == size - 1:
            # Just pop if its the last item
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


# MaxPairingHeap is defined below


class PairingNode:
    """
    PairingNode class for an item in the MaxPairingHeap
    """

    def __init__(self, key, payload):
        self.key = key
        self.payload = payload
        self.child = None  # Pointer to the first child
        self.next_sibling = None  # Pointer to the next sibling
        self.prev = None  # Pointer to the previous sibling or parent

    # def __repr__(self):
    #     """Helper for debugging."""
    #     return f"Node(key={self.key}, payload={self.payload})"


class MaxPairingHeap:
    """
    Implementation of a MaxPairingHeap. Utilizes two-pass scheme.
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
        Merges two heap nodes and their
        subtrees and returns the new root.
        """
        if node_a is None:
            return node_b
        if node_b is None:
            return node_a

        # Ensure node A is the one with the greater key
        if node_a.key < node_b.key:
            node_a, node_b = node_b, node_a

        #  Point node B to the old first child
        node_b.next_sibling = node_a.child

        # Point node B prev to its new parent (node A)
        node_b.prev = node_a

        # If an old first child existed, link its prev back to node B
        if node_a.child is not None:
            node_a.child.prev = node_b

        # Set node As child to the new first child (node B)
        node_a.child = node_b

        # A root node cannot have parents or siblings
        node_a.next_sibling = None
        node_a.prev = None

        return node_a

    def push(self, key, payload):
        """
        Adds a new item to the heap and returns it.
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
            raise IndexError("Cannot peek from an empty heap")
        return self.root.key, self.root.payload

    def pop(self):
        """
        Returns and also removes the key and payload of the max item.
        Uses the two-pass merging scheme.
        """
        if self.is_empty():
            raise IndexError("Cannot pop from an empty heap")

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
        Two-pass helper for the pop operation.
        """
        if first_sibling is None or first_sibling.next_sibling is None:
            # 0 or 1 child, no merging needed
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

            # Find the start of pair
            next_current = b.next_sibling

            # Merge pair and add to list
            merged_pairs.append(self._merge(a, b))

            # Move to next pair
            current = next_current

        # If odd number of siblings, add the last one
        if current is not None:
            current.prev = None
            current.next_sibling = None
            merged_pairs.append(current)

        # Right to left second merge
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
            # First child
            node.prev.child = node.next_sibling
        else:
            # Middle or last child
            node.prev.next_sibling = node.next_sibling

        if node.next_sibling is not None:
            # Link next sibling back to the previous one
            node.next_sibling.prev = node.prev

        # Reset node pointers
        node.prev = None
        node.next_sibling = None

    def increase_key(self, node_handle, new_key):
        """
        IncreaseKey operation to arbitrarily increase key of any node.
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
        Removes an arbitrary node from the heap.
        """
        if node_handle == self.root:
            return self.pop()

        # Remove the node from its parent and siblings
        self._cut_node(node_handle)

        # Get root of node's children
        first_child = node_handle.child
        merged_children = None

        if first_child is not None:
            # Merge children into ingle new heap
            merged_children = self._merge_siblings_two_pass(first_child)

        # Merge main heap withchildren's heap
        self.root = self._merge(self.root, merged_children)

        self.count -= 1
        return node_handle.payload
