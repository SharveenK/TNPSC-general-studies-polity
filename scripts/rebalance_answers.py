"""One-off: shuffle option order (fixed seed) so correct answers are spread over A-D.
Rewrites mcq/topic_tests/mcq_*.json one question per line. Safe to re-run (idempotent per seed only on fresh data)."""
import json, random
from mcq_lib import TOPIC_DIR, shuffled

rng = random.Random(2026)
for f in sorted(TOPIC_DIR.glob("mcq_*.json")):
    qs = [shuffled(q, rng) for q in json.loads(f.read_text(encoding="utf-8"))]
    f.write_text("[\n" + ",\n".join(json.dumps(q, ensure_ascii=False) for q in qs) + "\n]\n", encoding="utf-8")
print("rebalanced")
