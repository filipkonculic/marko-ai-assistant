class KnowledgeError(Exception):
    pass


class DuplicateDocumentVersionError(KnowledgeError):
    pass


class UnsupportedDocumentFormatError(KnowledgeError):
    pass


class InvalidDocumentVersionStatusError(KnowledgeError):
    pass
