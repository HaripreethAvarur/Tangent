"""Checks the haversine distance and the rough distance labels."""

from tangent_core.distance_bucket import distance_bucket  # meters to a label
from tangent_core.distance_in_meters import distance_in_meters  # the function under test


def test_same_point_is_zero_meters() -> None:
    """A point is 0 m from itself."""
    assert distance_in_meters(42.2780, -83.7382, 42.2780, -83.7382) == 0


def test_one_degree_of_latitude_is_about_111_km() -> None:
    """Moving one degree north is about 111,195 m anywhere on Earth."""
    assert abs(distance_in_meters(0.0, 0.0, 1.0, 0.0) - 111_195) < 1  # within one meter


def test_short_campus_distance() -> None:
    """0.00027 degrees of latitude is about 30 m, the kind of gap the app cares about."""
    assert 29 < distance_in_meters(42.2780, -83.7382, 42.27827, -83.7382) < 31


def test_distance_buckets() -> None:
    """Exact meters become one of five labels, rounding up."""
    assert distance_bucket(12) == "within 50 m"
    assert distance_bucket(50) == "within 50 m"  # the edge belongs to the smaller bucket
    assert distance_bucket(51) == "within 100 m"
    assert distance_bucket(137) == "within 200 m"
    assert distance_bucket(430) == "within 500 m"  # inside an event
    assert distance_bucket(900) == "within 1 km"  # with the neighbourhood distance chosen
