"""tangent-core: small, dependency-free building blocks for privacy-respecting proximity apps.

    from tangent_core import distance_in_meters, distance_bucket, search_box, jaccard_similarity, status_after_answers

No database, no web framework: plain functions you can drop into any Python backend."""

from tangent_core.distance_bucket import distance_bucket  # 137 m -> "within 200 m"
from tangent_core.distance_in_meters import distance_in_meters  # haversine distance
from tangent_core.jaccard_similarity import jaccard_similarity  # interest overlap from 0 to 1
from tangent_core.match_status import (  # the mutual consent state machine
    ALLOWED_MOVES, CONNECTED, DECLINED, EXPIRED, NO, PENDING, WAITING, YES, can_move, status_after_answers,
)
from tangent_core.search_box import search_box  # quick box for database prefiltering

__all__ = ["distance_in_meters", "distance_bucket", "search_box", "jaccard_similarity", "status_after_answers", "can_move",
           "ALLOWED_MOVES", "WAITING", "YES", "NO", "PENDING", "CONNECTED", "DECLINED", "EXPIRED"]
__version__ = "0.2.0"
