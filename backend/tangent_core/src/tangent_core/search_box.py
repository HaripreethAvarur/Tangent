"""A quick latitude and longitude box around a point, for databases to narrow a nearby search
before the exact (and slower) round distance is measured for the few people inside it."""

import math  # cos and radians

METERS_PER_DEGREE_OF_LATITUDE = 111_320  # roughly the same everywhere on Earth


def search_box(latitude: float, longitude: float, radius_meters: float) -> tuple[float, float, float, float]:
    """(lowest latitude, highest latitude, lowest longitude, highest longitude) that surely contains the circle.
    Longitude degrees shrink towards the poles, so the box is wider in degrees there."""
    latitude_margin = radius_meters / METERS_PER_DEGREE_OF_LATITUDE
    shrink_factor = max(math.cos(math.radians(latitude)), 0.01)  # never divide by zero at a pole
    longitude_margin = radius_meters / (METERS_PER_DEGREE_OF_LATITUDE * shrink_factor)
    return latitude - latitude_margin, latitude + latitude_margin, longitude - longitude_margin, longitude + longitude_margin
