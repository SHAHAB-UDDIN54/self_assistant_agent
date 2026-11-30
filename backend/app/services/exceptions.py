"""Domain-level service exceptions independent of HTTP transport."""


class NotFoundError(Exception):
    """Raised when a requested domain entity does not exist."""

    def __init__(self, entity: str, identifier: object) -> None:
        self.entity = entity
        self.identifier = identifier
        super().__init__(f"{entity} '{identifier}' was not found.")


class LLMServiceUnavailableError(Exception):
    """Raised when the LLM provider is unconfigured or unreachable."""


class LLMProviderError(Exception):
    """Raised when the upstream LLM provider fails, times out, or returns invalid output."""
