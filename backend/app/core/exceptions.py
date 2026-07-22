"""Application-level exceptions."""


class ResearchAgentError(Exception):
    """Base exception for all application errors."""


class ResearchRunNotFoundError(ResearchAgentError):
    """Raised when a research run id does not exist."""


class InvalidURLError(ResearchAgentError):
    """Raised when a URL fails safety/scheme validation (SSRF guard)."""


class LLMOutputValidationError(ResearchAgentError):
    """Raised when the LLM's structured output fails schema validation twice."""


class BrowserFetchError(ResearchAgentError):
    """Raised when a page cannot be loaded/extracted after retries."""


class NoSourcesProcessedError(ResearchAgentError):
    """Raised when every selected source failed to process."""
