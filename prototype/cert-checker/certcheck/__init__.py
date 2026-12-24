"""rq1-stack-cert/1 checker prototype (Python 3 stdlib only)."""

from .checker import check
from .errors import Verdict, CODES

__all__ = ["check", "Verdict", "CODES"]
