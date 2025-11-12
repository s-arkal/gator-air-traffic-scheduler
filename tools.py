from data_structures import MaxPairingHeap, MinPriorityQueue, PairingNode
from models import FlightRecord, Runway


class RunwayPool:
    """
    Creates and manages the RunwayPool using a MinPriorityQueue.
    """

    def __init__(self):
        # Runs off of a MinPriorityQueue
        self.heap = MinPriorityQueue()
        self.runway_count = 0

    def initialize(self, runway_count: int, output_file):
        """
        Initializes the RunwayPool with the given number of runways.
        All runways are free at time 0.
        """
        if runway_count <= 0:
            output_file.write(
                "Invalid input. Please provide a valid number of runways.\n"
            )
            return

        for i in range(1, runway_count + 1):
            # New runway object
            new_runway = Runway(runway_id=i, next_free_time=0)
            self.heap.push(key=new_runway, payload=new_runway.runway_id)

        self.runway_count = runway_count
        output_file.write(f"{runway_count} Runways are now available\n")

    def pop_best_runway(self) -> Runway:
        """
        Removes and returns the next best runway in terms of availability.
        """
        if self.heap.is_empty():
            return None

        key, payload = self.heap.pop()
        return key

    def push_runway(self, runway: Runway):
        """
        Pushes a runway with updations back into the heap.
        """
        self.heap.push(key=runway, payload=runway.runway_id)

    def add_new_runways(self, count: int, current_time: int, output_file):
        """
        Adds N new runways to the pool available at current time.
        """
        if count <= 0:
            output_file.write(
                "Invalid input. Please provide a valid number of runways.\n"
            )
            return

        # Create new IDs for the new runways
        start_id = self.runway_count + 1
        end_id = self.runway_count + count

        for i in range(start_id, end_id + 1):
            # Newly added runways are at current time
            new_runway = Runway(runway_id=i, next_free_time=current_time)
            self.heap.push(key=new_runway, payload=new_runway.runway_id)

        # Update the total count
        self.runway_count += count
        output_file.write(f"Additional {count} Runways are now available\n")


class PendingFlights:
    """
    Manages the PendingFlights queue using a MaxPairingHeap.
    """

    def __init__(self):
        self.heap = MaxPairingHeap()
        # Handles for PendingFlights
        self.handles = {}

    def is_empty(self) -> bool:
        return self.heap.is_empty()

    def submit_flight(self, flight: FlightRecord) -> None:
        """
        Adds a new flight to the queue.
        """
        # Create key
        key = (flight.priority, -flight.submit_time, -flight.flight_id)

        # Add it to the heap and get the node back
        node_handle = self.heap.push(key, flight)

        # Store as handle for easy lookup
        self.handles[flight.flight_id] = node_handle

    def pop_next_flight(self) -> FlightRecord:
        """
        Removes and returns the highest-priority flight.
        """
        if self.is_empty():
            return None

        flight_record = self.heap.pop()

        # Remove handle from the dictionary
        if flight_record.flight_id in self.handles:
            del self.handles[flight_record.flight_id]

        return flight_record

    def erase(self, flight_id: int) -> None:
        """
        Removes a flight by its ID.
        """
        if flight_id not in self.handles:
            return

        node_handle = self.handles[flight_id]
        self.heap.erase(node_handle)
        del self.handles[flight_id]

    def increase_priority(self, flight_id: int, new_key: tuple) -> None:
        """
        Updates priority of a flight.
        """
        if flight_id not in self.handles:
            return

        node_handle = self.handles[flight_id]
        self.heap.increase_key(node_handle, new_key)

    def get_handle(self, flight_id: int) -> PairingNode:
        """
        Returns the handle for a given flight by ID.
        """
        return self.handles.get(flight_id)
