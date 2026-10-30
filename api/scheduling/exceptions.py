class CalendarIntegrationError(Exception):
    pass


class CalendarAccountConfigurationError(CalendarIntegrationError):
    pass


class NextcloudUnavailableError(CalendarIntegrationError):
    pass


class CalendarProposalError(Exception):
    pass


class CalendarProposalStateError(CalendarProposalError):
    pass


class CalendarProposalValidationError(CalendarProposalError):
    pass
