"""Distance between two GPS points along the surface of the Earth (the haversine formula)."""

import math  # sin, cos, asin, sqrt and radians

EARTH_RADIUS_METERS = 6_371_000  # average radius of the Earth


def distance_in_meters(first_latitude: float, first_longitude: float,
                       second_latitude: float, second_longitude: float) -> float:
    """Return how many meters apart two points are, walking along the Earth's curve."""
    first_latitude_radians = math.radians(first_latitude)  # trigonometry works in radians, GPS in degrees
    second_latitude_radians = math.radians(second_latitude)
    latitude_difference = math.radians(second_latitude - first_latitude)  # north/south gap
    longitude_difference = math.radians(second_longitude - first_longitude)  # east/west gap
    # The haversine formula: "half_chord" is how far apart the points are on a unit sphere.
    half_chord = (math.sin(latitude_difference / 2) ** 2
                  + math.cos(first_latitude_radians) * math.cos(second_latitude_radians)
                  * math.sin(longitude_difference / 2) ** 2)
    central_angle = 2 * math.asin(math.sqrt(half_chord))  # angle between the points seen from Earth's centre
    return EARTH_RADIUS_METERS * central_angle  # angle times radius gives the distance along the surface
