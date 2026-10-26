class RuntimeConfigurationError(Exception):
    """Base exception for expected runtime configuration failures."""


class FunctionalityNotConfiguredError(RuntimeConfigurationError):
    pass


class FunctionalityUnavailableError(RuntimeConfigurationError):
    pass


class FunctionalityBusyError(RuntimeConfigurationError):
    pass


class ConfigurationRevisionError(Exception):
    """Base exception for invalid configuration revision operations."""


class ConfigurationProfileDeactivationError(ConfigurationRevisionError):
    pass


class DraftRevisionAlreadyExistsError(ConfigurationRevisionError):
    pass


class DraftRevisionRequiredError(ConfigurationRevisionError):
    pass


class RevisionBaseRequiredError(ConfigurationRevisionError):
    pass


class RevisionActivationConflictError(ConfigurationRevisionError):
    pass


class RevisionActivationFailedError(ConfigurationRevisionError):
    pass


class APIKeyDecryptionError(RuntimeConfigurationError):
    pass
