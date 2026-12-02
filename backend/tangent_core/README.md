# tangent-core

Small, dependency-free building blocks for apps that connect people who are physically near each other, without exposing where anyone is or who they are until both agree.

It is the core of [Tangent](https://github.com/HaripreethAvarur/Tangent), separated so any project can reuse it.

```bash
pip install "git+https://github.com/HaripreethAvarur/Tangent#subdirectory=backend/tangent_core"
```

## What is inside

| Function | What it does |
|---|---|
| `distance_in_meters(lat1, lon1, lat2, lon2)` | Haversine distance along the Earth's surface |
| `distance_bucket(meters)` | Turns an exact distance into a coarse label ("within 50 m", "within 100 m", "within 200 m", "within 500 m", "within 1 km"), so the exact distance is never shown |
| `search_box(lat, lon, radius)` | A latitude and longitude box that surely contains the circle, so a database can narrow a nearby search with an index before exact distances are measured |
| `jaccard_similarity(tags_a, tags_b)` | Interest overlap from 0 to 1 |
| `status_after_answers(first, second)` | The mutual consent rule: both `yes` gives `connected`, any `no` gives `declined`, otherwise `pending` |
| `can_move(current, new)` | The allowed state changes; `connected`, `declined` and `expired` are final |

```python
from tangent_core import distance_bucket, distance_in_meters, jaccard_similarity, status_after_answers

meters = distance_in_meters(42.2780, -83.7382, 42.27827, -83.7382)   # about 30
print(distance_bucket(meters))                                        # "within 50 m"
print(jaccard_similarity({"music", "AI"}, {"music", "chess"}))        # 0.333...
print(status_after_answers("yes", "yes"))                             # "connected"
```

## Why a consent state machine

Reveal-on-mutual-consent sounds simple, but the edge cases matter for safety: a late yes must not revive an expired match, a no must end things without telling the other person who said it, and nothing may move out of a final state. Encoding that as a tiny, fully tested state machine makes it easy to reuse correctly.

## Tests

```bash
pip install pytest && pytest tests
```

Licensed AGPL-3.0-only, like Tangent.
