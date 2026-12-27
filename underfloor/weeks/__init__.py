"""The organisations. Each is one module that says who lives there, what is going on, and what words do."""
from . import quill_stille, tallow_court

WEEKS = {w.ID: w for w in (tallow_court, quill_stille)}
