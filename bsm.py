from dataclasses import dataclass

@dataclass
class BSM:
    """
    SAE J2735 Basic Safety Message (BSM) Data Structure.
    Broadcasted periodically (10 Hz) by On-Board Units (OBUs).
    """
    vehicle_id: str
    x: float
    y: float
    speed: float          # in m/s
    heading: float        # in degrees (0 - 360)
    timestamp: float      # epoch time in seconds
    seq_num: int
    payload: str = "NORMAL_STATUS"

    def to_dict(self) -> dict:
        """Utility method to convert BSM instance to dictionary."""
        return {
            "vehicle_id": self.vehicle_id,
            "x": self.x,
            "y": self.y,
            "speed": self.speed,
            "heading": self.heading,
            "timestamp": self.timestamp,
            "seq_num": self.seq_num,
            "payload": self.payload
        }
    