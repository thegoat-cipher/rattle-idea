"""Error type and error-code constants for the P0 budget prototype."""

from __future__ import annotations

# Lexer / parser / grammar restriction codes
E_EMPTY_INPUT = "E_EMPTY_INPUT"
E_UNEXPECTED_CHAR = "E_UNEXPECTED_CHAR"
E_UNEXPECTED_TOKEN = "E_UNEXPECTED_TOKEN"
E_TRAILING_INPUT = "E_TRAILING_INPUT"
E_TACTIC = "E_TACTIC"
E_UNSUPPORTED_OP = "E_UNSUPPORTED_OP"
E_UNKNOWN_FUNCTION = "E_UNKNOWN_FUNCTION"
E_BAD_FUNCTION_ID = "E_BAD_FUNCTION_ID"
E_NEGATIVE_LITERAL = "E_NEGATIVE_LITERAL"
E_NUMERAL_RANGE = "E_NUMERAL_RANGE"
E_UNCLOSED_PAREN = "E_UNCLOSED_PAREN"
E_EXPECTED_TERM = "E_EXPECTED_TERM"
E_EXPECTED_FORMULA = "E_EXPECTED_FORMULA"
E_CHAINED_COMPARISON = "E_CHAINED_COMPARISON"
E_PARAM_PRODUCT = "E_PARAM_PRODUCT"
E_WEIGHT_PRODUCT = "E_WEIGHT_PRODUCT"
E_NESTED_PRODUCT = "E_NESTED_PRODUCT"
E_UNGUARDED_SUB = "E_UNGUARDED_SUB"
E_STRICT_LT_OUTSIDE_ANTECEDENT = "E_STRICT_LT_OUTSIDE_ANTECEDENT"
E_WEIGHT_NOT_ALLOWED = "E_WEIGHT_NOT_ALLOWED"

# Scope / checking / table codes
E_UNKNOWN_PARAM = "E_UNKNOWN_PARAM"
E_PHI_MISSING = "E_PHI_MISSING"
E_PHI_FORMAT = "E_PHI_FORMAT"
E_PHI_RANGE = "E_PHI_RANGE"
E_PARAM_RANGE = "E_PARAM_RANGE"
E_BINDING = "E_BINDING"
E_UNBOUNDED = "E_UNBOUNDED"
E_DOMAIN_TOO_LARGE = "E_DOMAIN_TOO_LARGE"
E_OVERFLOW = "E_OVERFLOW"
E_UNDERFLOW = "E_UNDERFLOW"
E_CLI = "E_CLI"


class BudgetError(Exception):
    """A rejection with a stable machine-readable code."""

    def __init__(self, code: str, message: str, pos: int | None = None) -> None:
        self.code = code
        self.message = message
        self.pos = pos
        super().__init__(message)

    def __str__(self) -> str:  # pragma: no cover - trivial formatting
        if self.pos is not None:
            return f"{self.message} (at position {self.pos})"
        return self.message
