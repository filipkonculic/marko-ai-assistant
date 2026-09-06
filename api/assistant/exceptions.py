class AssistantError(Exception):
    """Base exception for expected assistant failures."""


class LanguageModelUnavailableError(AssistantError):
    pass


class LanguageModelTimeoutError(AssistantError):
    pass


class LanguageModelResponseError(AssistantError):
    pass

