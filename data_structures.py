class MinPriorityQueue:
    def __init__(self):
        # The heap is stored as a list.
        # Index 0 is the root (the minimum item).
        self.heap = []

    def __len__(self):
        return len(self.heap)

    def is_empty(self):
        return len(self.heap) == 0

    # --- Public Methods ---

    def push(self, item):
        """
        Adds an item to the priority queue.
        Time complexity: O(log n)
        """
        # 1. Add the new item to the end of the list
        self.heap.append(item)

        # 2. Bubble it up to its correct position
        self._bubble_up(len(self.heap) - 1)

    def pop(self):
        """
        Removes and returns the smallest item from the queue.
        Time complexity: O(log n)
        """
        if self.is_empty():
            raise IndexError("pop from an empty priority queue")

        # 1. Handle the easy cases
        if len(self.heap) == 1:
            return self.heap.pop()

        # 2. Store the root (min item) to return later
        min_item = self.heap[0]

        # 3. Move the *last* item in the heap to the root
        self.heap[0] = self.heap.pop()

        # 4. Bubble the new root down to its correct position
        self._bubble_down(0)

        return min_item

    def peek(self):
        """
        Returns the smallest item without removing it.
        Time complexity: O(1)
        """
        if self.is_empty():
            raise IndexError("peek from an empty priority queue")
        return self.heap[0]

    # --- Private ("Internal") Helper Methods ---

    def _swap(self, i, j):
        """Swaps two elements in the heap list."""
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]

    def _bubble_up(self, index):
        """
        Moves an item UP the heap to restore the heap property.
        Used after a push.
        """
        parent_index = (index - 1) // 2

        # Keep bubbling up as long as we are not at the root (index > 0)
        # and the current item is smaller than its parent.
        while index > 0 and self.heap[index] < self.heap[parent_index]:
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
        while True:
            left_child_index = (2 * index) + 1
            right_child_index = (2 * index) + 2
            smallest_child_index = index  # Assume current node is smallest

            # Check if left child exists and is smaller
            if (
                left_child_index < len(self.heap)
                and self.heap[left_child_index] < self.heap[smallest_child_index]
            ):
                smallest_child_index = left_child_index

            # Check if right child exists and is smaller *than the new smallest*
            if (
                right_child_index < len(self.heap)
                and self.heap[right_child_index] < self.heap[smallest_child_index]
            ):
                smallest_child_index = right_child_index

            # If the smallest child is still the current node, we are done
            if smallest_child_index == index:
                break

            # Otherwise, swap with the smallest child and continue down
            self._swap(index, smallest_child_index)
            index = smallest_child_index
