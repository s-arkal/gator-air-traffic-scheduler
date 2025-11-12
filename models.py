from enum import Enum
from tkinter.constants import NONE


class FlightStatus(Enum):
    """
    Enum for flight status.
    """

    PENDING = 1
    SCHEDULED = 2
    IN_PROGRESS = 3
    LANDED = 4


class Runway:
    """
    Data object representing a single runway.
    The Runway pool will interact with this model.
    """

    def __init__(self, runway_id: int, next_free_time: int = 0) -> None:
        self.runway_id = runway_id
        self.next_free_time = next_free_time

    def __lt__(self, other: "Runway") -> bool:
        """
        "Dunder/magic" method for Runway objects to provide "less-than" comparison.
        Compare by next_free_time or runway_id if next_free_time is equal.
        """

        if self.next_free_time < other.next_free_time:
            return True
        elif self.next_free_time == other.next_free_time:
            return self.runway_id < other.runway_id
        return False

    def __repr__(self) -> str:
        """A helper for debugging"""
        return f"Runway(id={self.runway_id}, free_at={self.next_free_time})"


class FlightRecord:
    """
    Data object representing a single flight record.
    """

    def __init__(
        self,
        flight_id: int,
        airline_id: int,
        submit_time: int,
        priority: int,
        duration: int,
    ) -> None:
        # Information about the flight record
        self.flight_id = flight_id
        self.airline_id = airline_id
        self.submit_time = submit_time
        self.priority = priority
        self.duration = duration

        # Information about the flight's status and runway assignment
        self.state = FlightStatus.PENDING
        self.runway_id = None
        self.start_time = -1
        self.eta = -1

        def is_unsatisfied(self) -> bool:
            """
            Returns True if the flight is unsatisfied, False otherwise.
            """
            return (
                self.state == FlightStatus.PENDING
                or self.state == FlightStatus.SCHEDULED
            )

        def __repr__(self) -> str:
            """A helper for debugging"""
            return (
                f"FlightRecord(id={self.flight_id}, p={self.priority}, "
                f"state={self.state}, eta={self.eta})"
            )
