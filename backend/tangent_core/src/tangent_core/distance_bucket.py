"""Turns an exact distance into a rough label, so nobody learns anyone's exact position."""


def distance_bucket(distance_meters: float) -> str:
    """137 m becomes "within 200 m". Only these five labels are ever shown to users."""
    if distance_meters <= 50:  # very close, probably the same room or lawn
        return "within 50 m"
    if distance_meters <= 100:
        return "within 100 m"
    if distance_meters <= 200:
        return "within 200 m"  # the campus radius
    if distance_meters <= 500:
        return "within 500 m"  # inside an event the radius is the whole venue
    return "within 1 km"  # the widest distance anyone can choose
