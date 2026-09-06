from abc import ABC, abstractmethod


class LanguageModelClient(ABC):
    @abstractmethod
    def generate(self, prompt: str) -> str:
        """Generate an answer for a complete prompt."""
        raise NotImplementedError

