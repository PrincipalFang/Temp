from typing import Any, Dict

from .node import GradioNode, GradioNodeClassManager


class GradioNodeConstructor:
    __slots__ = "manager"

    def __init__(self, manager: GradioNodeClassManager) -> None:
        self.manager = manager

    def construct(self, layout: Dict[str, Any]) -> GradioNode:
        node_class = self.manager.get_class(layout["type"])

        node_instance = node_class()
