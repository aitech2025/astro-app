"""One module per system. Each reads the same birth details and never sees another's result."""
from app.domains.interpretation.systems import kp, parashari, prashna

READERS = {"parashari": parashari.read, "kp": kp.read, "prashna": prashna.read}
