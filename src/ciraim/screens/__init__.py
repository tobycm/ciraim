from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ciraim.context import AppContext


@dataclass
class Screen(ABC):
    @abstractmethod
    def on_enter(self, context: "AppContext"):
        pass

    @abstractmethod
    def update(self, context: "AppContext"):
        pass

    @abstractmethod
    def draw(self, context: "AppContext"):
        pass

    @abstractmethod
    def on_exit(self, context: "AppContext"):
        pass
