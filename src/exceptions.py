"""Custom exception hierarchy for Ulili Amazon Seller Intelligence."""


class MissingColumnError(Exception):
    """Raised when a required column is absent from a loaded DataFrame."""

    def __init__(self, column_name: str, file_name: str) -> None:
        self.column_name = column_name
        self.file_name = file_name
        super().__init__(f"Required column '{column_name}' not found in '{file_name}'")


class InvalidCurrencyError(Exception):
    """Raised when a row's currency does not match the expected value."""

    def __init__(self, found_currency: str, expected_currency: str) -> None:
        self.found_currency = found_currency
        self.expected_currency = expected_currency
        super().__init__(
            f"Invalid currency '{found_currency}'; expected '{expected_currency}'"
        )


class EmptyDataError(Exception):
    """Raised when a file produces an empty DataFrame after loading."""

    def __init__(self, file_name: str) -> None:
        self.file_name = file_name
        super().__init__(f"File '{file_name}' produced no usable rows after loading")


class InsufficientDataError(Exception):
    """Raised when a DataFrame lacks enough data to compute metrics."""

    def __init__(self, reason: str) -> None:
        self.reason = reason
        super().__init__(f"Insufficient data for analysis: {reason}")
