from data_structures import MaxPairingHeap, MinPriorityQueue, PairingNode
from models import FlightRecord, Runway


class RunwayPool:
    """
    Manages the 'Runway Pool' using a MinPriorityQueue.
    This class wraps the heap to provide project-specific methods.
    """

    def __init__(self):
        # The pool's "engine" is the min-heap
        self.heap = MinPriorityQueue()
        self.runway_count = 0

    def initialize(self, runway_count: int, output_file):
        """
        Fills the heap with the initial set of runways,
        [cite_start]all free at time 0. [cite: 154-155]
        """
        if runway_count <= 0:
            output_file.write(
                "Invalid input. Please provide a valid number of runways.\n"
            )
            return

        for i in range(1, runway_count + 1):
            # Create a new runway object
            new_runway = Runway(runway_id=i, next_free_time=0)

            # The runway object itself is the 'key' (for comparison)
            # The 'payload' is its unique ID
            self.heap.push(key=new_runway, payload=new_runway.runway_id)

        self.runway_count = runway_count
        output_file.write(f"{runway_count} Runways are now available\n")

    def pop_best_runway(self) -> Runway:
        """
        Gets the next available runway (the one at the top
        of the min-heap) and removes it.
        """
        if self.heap.is_empty():
            return None

        key, payload = self.heap.pop()
        return key  # The key is the Runway object

    def push_runway(self, runway: Runway):
        """
        Pushes a runway (presumably with an updated next_free_time)
        back into the heap.
        """
        self.heap.push(key=runway, payload=runway.runway_id)

    def add_new_runways(self, count: int, current_time: int, output_file):
        """
        Adds 'count' new runways to the pool, all available
        [cite_start]at 'current_time'. [cite: 287-288]
        """
        if count <= 0:
            output_file.write(
                "Invalid input. Please provide a valid number of runways.\n"
            )
            return

        # Create 'count' new runways with consecutive IDs
        start_id = self.runway_count + 1
        end_id = self.runway_count + count

        for i in range(start_id, end_id + 1):
            # New runways are available at 'current_time'
            new_runway = Runway(runway_id=i, next_free_time=current_time)
            self.heap.push(key=new_runway, payload=new_runway.runway_id)

        # Update the total count
        self.runway_count += count
        output_file.write(f"Additional {count} Runways are now available\n")


class PendingFlights:
    """
    Manages the 'Pending Flights Queue' using a MaxPairingHeap.
    [cite_start]This class also manages the 'Handles' hash table [cite: 120-123]
    for all pending flights.
    """

    def __init__(self):
        self.heap = MaxPairingHeap()
        # [cite_start]This is the 'Handles' hash table [cite: 121]
        self.handles = {}  # Maps: {flight_id -> PairingNode object}

    def is_empty(self) -> bool:
        return self.heap.is_empty()

    def submit_flight(self, flight: FlightRecord) -> None:
        """
        Adds a new flight to the queue.
        The payload of the heap node *is* the FlightRecord object.
        """
        # [cite_start]Create the key as defined in the project [cite: 81-83]
        key = (flight.priority, -flight.submit_time, -flight.flight_id)

        # Add to the heap and get the node "handle"
        node_handle = self.heap.push(key, flight)

        # Store the handle in our hash table for O(1) lookup
        self.handles[flight.flight_id] = node_handle

    def pop_next_flight(self) -> FlightRecord:
        """
        Pops and returns the highest-priority flight (FlightRecord object)
        from the queue.
        """
        if self.is_empty():
            return None

        # The payload is the FlightRecord object
        flight_record = self.heap.pop()

        # Remove its handle from our map
        if flight_record.flight_id in self.handles:
            del self.handles[flight_record.flight_id]

        return flight_record

    def erase(self, flight_id: int) -> None:
        """
        Removes a flight from the pending queue given its ID.
        """
        if flight_id not in self.handles:
            return

        node_handle = self.handles[flight_id]
        self.heap.erase(node_handle)
        del self.handles[flight_id]

    def increase_priority(self, flight_id: int, new_key: tuple) -> None:
        """
        Updates a node's key to a new, *larger* value.
        """
        if flight_id not in self.handles:
            return

        node_handle = self.handles[flight_id]
        self.heap.increase_key(node_handle, new_key)

    def get_handle(self, flight_id: int) -> PairingNode:
        """
        Returns the node handle for a given flight_id.
        """
        return self.handles.get(flight_id)
