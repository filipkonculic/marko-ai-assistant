class KnowledgeError(Exception):
    pass


class DuplicateDocumentVersionError(KnowledgeError):
    pass


class UnsupportedDocumentFormatError(KnowledgeError):
    pass


class DocumentVersionAlreadyCurrentError(KnowledgeError):
    pass


class DocumentHasNoActiveVersionError(KnowledgeError):
    pass


class DocumentInUseError(KnowledgeError):
    pass


class KnowledgeBaseNotConfiguredError(KnowledgeError):
    pass


class KnowledgeBaseBusyError(KnowledgeError):
    pass


class KnowledgeBaseRebuildError(KnowledgeError):
    pass
