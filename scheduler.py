from data_structures import MinPriorityQueue
from models import FlightRecord, FlightStatus
from tools import PendingFlights, RunwayPool


class Scheduler:
    """
    This class implements the main scheduler logic.
    Initializes all the required data structures.
    Defines all the operations.
    """

    def __init__(self, output_file):
        # Output file
        self.output_file = output_file
        self.current_time = 0

        # Pending Flights Queue
        self.pending_flights = PendingFlights()

        # Runway Pool
        self.runway_pool = RunwayPool()

        # Active Flights
        self.active_flights = {}

        # Timetable (Completions Queue - Binary Min Heap)
        self.timetable = MinPriorityQueue()

        # Airline Index (Hash Table)
        self.airline_index = {}

        # Note: Handles (Hash Table) is implemented inside PendingFlights

        self.is_initialized = False

    def _write(self, message: str):
        """Write a line to the output file."""
        self.output_file.write(message + "\n")

    # TIME ADVANCEMENT IMPLEMENTATION BEGINS HERE

    def _advance_time_to(self, new_time: int):
        """
        Time advancement function that implements the main two-phase updation process.
        This runs before any operation that provides a time.
        """
        self.current_time = new_time

        # Phase 1: Settle completions
        self._settle_completions()

        # Promotion Step
        self._promote_to_inprogress()

        # Phase 2: Reschedule Unsatisfied
        changed_etas = self._reschedule_unsatisfied()

        # Print Updated ETAs if applicable
        self._print_updated_etas(changed_etas)

    def _settle_completions(self):
        """
        Phase 1: Settle completions function that finds all flights with ETA <= current_time,
        prints them and removes them from the system.
        """
        while (
            not self.timetable.is_empty()
            and self.timetable.peek()[0][0] <= self.current_time
        ):
            # Key is (ETA, flight_id)
            key, flight_id = self.timetable.pop()
            eta = key[0]

            # Get flight object
            flight = self.active_flights.get(flight_id)
            if not flight:
                continue  # Continue since flight is already cancelled/grounded

            # Write landing message to output
            self._write(f"Flight {flight_id} has landed at time {eta}")

            # Remove from all data structures
            del self.active_flights[flight_id]
            # Note: Already removed from timetable using pop earlier, and it cannot be in either airline_index (as InProgress
            # cannot be in airline index) or pending_flights (as it is removed during rescheduling step)

            # Sanity check to ensure flight is removed from airline_index
            if flight.airline_id in self.airline_index:
                self.airline_index[flight.airline_id].discard(flight_id)

    def _promote_to_inprogress(self):
        """
        Promotion Step to find scheduled flights with start_time <= current_time (that have started) as 'InProgress'
        """
        for flight in self.active_flights.values():
            if (
                flight.state == FlightStatus.SCHEDULED
                and flight.start_time <= self.current_time
            ):
                flight.state = FlightStatus.IN_PROGRESS

                # InProgress flights are no longer "unsatisfied" so they are removed from airline index
                if flight.airline_id in self.airline_index:
                    self.airline_index[flight.airline_id].discard(flight.flight_id)

    def _reschedule_unsatisfied(self) -> dict:
        """
        Phase 2: Reschedule unsatisfied flights (Pending or Scheduled) from scratch.
        """
        changed_etas = {}

        # Collect all unsatisfied flights into a temporary queue
        temp_pending_queue = PendingFlights()

        # Create a brand new, clean runway pool
        new_runway_heap = MinPriorityQueue()

        all_runways = {}
        while not self.runway_pool.heap.is_empty():
            runway_obj, _ = self.runway_pool.heap.pop()
            all_runways[runway_obj.runway_id] = runway_obj

        for flight in self.active_flights.values():
            if flight.is_unsatisfied():
                old_eta = flight.eta  # Store old ETA

                # Reset flight to PENDING
                flight.state = FlightStatus.PENDING
                flight.eta = old_eta

                # Add to temp queue to be rescheduled
                temp_pending_queue.submit_flight(flight)

                # Remove from timetable
                if self.timetable.handles.get(flight.flight_id):
                    self.timetable.erase(flight.flight_id)

            elif flight.state == FlightStatus.IN_PROGRESS:
                # This flight is blocking the runway
                runway = all_runways.get(flight.runway_id)
                if runway:
                    runway.next_free_time = flight.eta

        # Add all runways back to the new heap after updation
        for runway_obj in all_runways.values():
            runway_obj.next_free_time = max(
                self.current_time, runway_obj.next_free_time
            )
            new_runway_heap.push(key=runway_obj, payload=runway_obj.runway_id)

        old_count = self.runway_pool.runway_count
        self.runway_pool = RunwayPool()
        self.runway_pool.heap = new_runway_heap
        self.runway_pool.runway_count = old_count

        # Perform Greedy Scheduling
        while not temp_pending_queue.is_empty():
            flight = temp_pending_queue.pop_next_flight()
            old_eta = flight.eta  # Get the old

            # Get best runway
            best_runway = self.runway_pool.pop_best_runway()

            # Assign times
            start_time = max(self.current_time, best_runway.next_free_time)
            eta = start_time + flight.duration

            # Update flight record
            flight.state = FlightStatus.SCHEDULED
            flight.runway_id = best_runway.runway_id
            flight.start_time = start_time
            flight.eta = eta

            # Update runway and add it back
            best_runway.next_free_time = eta
            self.runway_pool.push_runway(best_runway)

            # Add to timetable (Key:
            self.timetable.push(key=(eta, flight.flight_id), payload=flight.flight_id)

            # Check if ETA changed
            if eta != old_eta:
                changed_etas[flight.flight_id] = eta

        return changed_etas

    def _print_updated_etas(self, changed_etas: dict):
        """
        Prints the updated ETAs if any ETAs changed
        """
        if not changed_etas:
            return

        # Sort by increasing flightID
        sorted_ids = sorted(changed_etas.keys())
        parts = [f"{fid}: {changed_etas[fid]}" for fid in sorted_ids]
        self._write(f"Updated ETAs: [{', '.join(parts)}]")

    # OPERATION IMPLEMENTATION BEGINS HERE

    def op_initialize(self, runway_count: int):
        """
        Initializes the scheduler with the given number of runways.
        """
        self.runway_pool.initialize(runway_count, self.output_file)
        self.is_initialized = True

    def op_submit_flight(self, flight_id, airline_id, submit_time, priority, duration):
        """
        Submits a flight to the scheduler.
        """
        # Advance time before operation
        self._advance_time_to(submit_time)

        # Check for duplicate flight
        if flight_id in self.active_flights:
            self._write("Duplicate FlightID")
            return

        # Create and add flight record
        flight = FlightRecord(flight_id, airline_id, submit_time, priority, duration)

        # Add to Active Flights table
        self.active_flights[flight_id] = flight

        # Add to Pending Flights queue
        self.pending_flights.submit_flight(flight)

        # Add to Airline Index
        if airline_id not in self.airline_index:
            self.airline_index[airline_id] = set()
        self.airline_index[airline_id].add(flight_id)

        # [cite_start]4. Reschedule (post-operation) [cite: 170]
        changed_etas = self._reschedule_unsatisfied()

        # [cite_start]5. Print new flight's ETA [cite: 171, 177]
        self._write(f"Flight {flight_id} scheduled - ETA: {flight.eta}")

        # [cite_start]6. Print Updated ETAs [cite: 173]
        if flight_id in changed_etas:
            del changed_etas[flight_id]
        self._print_updated_etas(changed_etas)

    def op_cancel_flight(self, flight_id, current_time):
        # [cite_start]1. Advance time [cite: 218]
        self._advance_time_to(current_time)

        # 2. Lookup flight
        flight = self.active_flights.get(flight_id)

        if not flight:
            self._write(f"Flight {flight_id} does not exist")
            return

        # [cite_start]3. Check state [cite: 222]
        if flight.state == FlightStatus.IN_PROGRESS:
            self._write(f"Cannot cancel. Flight {flight_id} has already departed")
            return

        # [cite_start]4. Else (Pending or Scheduled-not-started): Remove it [cite: 223]
        self._write(f"Flight {flight_id} has been canceled")

        # Remove from all structures
        if self.timetable.handles.get(flight_id):
            self.timetable.erase(flight_id)
        if self.pending_flights.get_handle(flight_id):
            self.pending_flights.erase(flight_id)
        if flight.airline_id in self.airline_index:
            self.airline_index[flight.airline_id].discard(flight_id)

        del self.active_flights[flight_id]

        # [cite_start]5. Reschedule [cite: 228]
        changed_etas = self._reschedule_unsatisfied()
        self._print_updated_etas(changed_etas)

    def op_reprioritize(self, flight_id, current_time, new_priority):
        # [cite_start]1. Advance time [cite: 241]
        self._advance_time_to(current_time)

        flight = self.active_flights.get(flight_id)
        if not flight:
            self._write(f"Flight {flight_id} not found")
            return

        if flight.state == FlightStatus.IN_PROGRESS:
            self._write(f"Cannot reprioritize. Flight {flight_id} has already departed")
            return

        # [cite_start]2. Update priority [cite: 249]
        old_priority = flight.priority
        flight.priority = new_priority

        # If it's in the pending queue, we must update the heap
        handle = self.pending_flights.get_handle(flight_id)
        if handle:
            new_key = (new_priority, -flight.submit_time, -flight.flight_id)
            if new_key > handle.key:
                # Priority increased: use increase_key
                self.pending_flights.increase_priority(flight_id, new_key)
            elif new_key < handle.key:
                # Priority decreased: must use erase + insert
                self.pending_flights.erase(flight_id)
                self.pending_flights.submit_flight(flight)

        # If it was 'Scheduled', we just changed flight.priority.
        # The next reschedule will pick up the new priority.

        self._write(
            f"Priority of Flight {flight_id} has been updated to {new_priority}"
        )

        # [cite_start]3. Reschedule [cite: 250]
        changed_etas = self._reschedule_unsatisfied()
        self._print_updated_etas(changed_etas)

    def op_add_runways(self, count, current_time):
        # [cite_start]1. Advance time [cite: 284]
        self._advance_time_to(current_time)

        # 2. Add runways
        self.runway_pool.add_new_runways(count, current_time, self.output_file)

        # [cite_start]3. Reschedule [cite: 289]
        changed_etas = self._reschedule_unsatisfied()
        self._print_updated_etas(changed_etas)

    def op_ground_hold(self, airline_low, airline_high, current_time):
        # [cite_start]1. Advance time [cite: 316]
        self._advance_time_to(current_time)

        if airline_high < airline_low:
            self._write("Invalid input. Please provide a valid airline range.")
            return

        self._write(
            f"Flights of the airlines in the range [{airline_low}, {airline_high}] have been grounded"
        )

        flights_to_remove = []
        # Find flights in range by looping through airline_index
        for airline_id in range(airline_low, airline_high + 1):
            if airline_id in self.airline_index:
                # Add all flight_ids from this airline's set
                flights_to_remove.extend(list(self.airline_index[airline_id]))

        # Remove them
        for flight_id in flights_to_remove:
            # (Same removal logic as CancelFlight)
            if self.timetable.handles.get(flight_id):
                self.timetable.erase(flight_id)
            if self.pending_flights.get_handle(flight_id):
                self.pending_flights.erase(flight_id)

            flight = self.active_flights.get(flight_id)
            if flight:
                if flight.airline_id in self.airline_index:
                    self.airline_index[flight.airline_id].discard(flight_id)
                del self.active_flights[flight_id]

        # [cite_start]Reschedule [cite: 320]
        changed_etas = self._reschedule_unsatisfied()
        self._print_updated_etas(changed_etas)

    def op_print_active(self):
        # [cite_start]Do not change current_time [cite: 347]
        if not self.active_flights:
            self._write("No active flights")
            return

        # [cite_start]Sort by flightID [cite: 348]
        sorted_ids = sorted(self.active_flights.keys())
        for flight_id in sorted_ids:
            flight = self.active_flights[flight_id]

            # [cite_start]Pending flights show -1 for times/runway [cite: 350]
            if flight.state == FlightStatus.PENDING:
                r, s, e = -1, -1, -1
            else:
                r, s, e = flight.runway_id, flight.start_time, flight.eta

            self._write(
                f"[flight{flight.flight_id}, airline{flight.airline_id}, "
                f"runway{r}, start{s}, ETA{e}]"
            )

    def op_print_schedule(self, t1, t2):
        # [cite_start]Do not change current_time [cite: 371]
        results = []
        for flight in self.active_flights.values():
            # [cite_start]Filter: Scheduled-but-not-started, in ETA range [cite: 373-376]
            if (
                flight.state == FlightStatus.SCHEDULED
                and flight.start_time > self.current_time
                and t1 <= flight.eta <= t2
            ):
                # Sort by (ETA, flight_id)
                results.append(((flight.eta, flight.flight_id), flight.flight_id))

        if not results:
            self._write("There are no flights in that time period")
            return

        results.sort()  # Sort by key (ETA, flightID) [cite: 377]
        for _, flight_id in results:
            self._write(f"[{flight_id}]")

    def op_tick(self, t: int):
        # [cite_start]1. Advance time (which does all the work) [cite: 395]
        self._advance_time_to(t)

    def op_quit(self):
        """Handles the Quit() command."""
        self._write("Program Terminated!!")
