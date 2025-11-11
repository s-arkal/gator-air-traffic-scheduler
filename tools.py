from data_structures import MinPriorityQueue
from models import runway


class runwayPool:
    def __init__(self) -> None:
        # runwayPool is implemented using a binary min-heap.
        self.heap = MinPriorityQueue()
        self.runway_count = 0

    def initialize(self, runwayCount: int) -> None:
        """
        Initializes the heap with the initial set of runways,
        all free at time 0.
        """

        if runwayCount <= 0:
            print("Invalid input. Please provide a valid number of runways.")
            return

        # Loop from 1 to runwayCount (inclusive)
        for i in range(1, runwayCount + 1):
            # Create runway, free at time 0
            new_runway = runway(runwayID=i, nextFreeTime=0)
            # Add the new runway object to the heap
            self.heap.push(new_runway)

        self.runway_count = runwayCount
        # Print confirmation as required by the project
        print(f"{runwayCount} Runways are now available")

    def get_best_runway(self) -> runway:
        """
        Gets the next available runway (the one at the top
        of the min-heap) and removes it.
        """
        if self.heap.is_empty():
            print("No runways exist.")
            # TODO:maybe raise an exception or handle the error gracefully?
        return self.heap.pop()

    def add_runway_back(self, runway_obj: runway) -> None:
        """
        Pushes a runway (presumably with an updated nextFreeTime)
        back into the heap.
        """
        self.heap.push(runway_obj)

    def add_new_runways(self, count: int, currentTime: int) -> None:
        """
        [cite_start]Implements the AddRunways operation[cite: 281].
        """
        if count <= 0:
            print("Invalid input. Please provide a valid number of runways.")
            return

        # Create 'count' new runways with consecutive IDs
        start_id = self.runway_count + 1
        end_id = self.runway_count + count

        for i in range(start_id, end_id + 1):
            new_runway = runway(runwayID=i, nextFreeTime=currentTime)
            self.heap.push(new_runway)

        self.runway_count += count
        print(f"Additional {count} Runways are now available")
