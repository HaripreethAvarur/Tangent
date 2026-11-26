"""Turns an exact distance into a rough label, so nobody learns anyone's exact position."""


def distance_bucket(distance_meters: float) -> str:
    """137 m becomes "within 200 m". Only these three labels are ever shown to users."""
    if distance_meters <= 50:  # very close, probably the same room or lawn
        return "within 50 m"
    if distance_meters <= 100:
        return "within 100 m"
    return "within 200 m"  # nearby search never returns anyone further than 200 m
