from abc import ABC, abstractmethod
from functools import partial
from typing import Any, Dict, List, Type

import gradio
from gradio.blocks import BlockContext
from gradio.components.base import Component

GradioBranchInstance = BlockContext
GradioLeafInstance = Component
GradioBranchClass = Type[GradioBranchInstance]
GradioLeafClass = Type[GradioLeafInstance]


class GradioNode(ABC):
    __slots__ = ("text", "key", "keywords")

    def __init__(
        self,
        text: str | None = None,
        key: str | None = None,
        keywords: Dict[str, Any] | None = None,
    ):
        super().__init__()
        self.text: str | None = text
        self.key: str | None = key
        self.keywords: Dict[str, Any] | None = keywords

    @abstractmethod
    def create(self) -> GradioBranchInstance | GradioLeafInstance:
        pass

    @abstractmethod
    def create_instance(self) -> GradioBranchInstance | GradioLeafInstance:
        pass


class GradioBranchNode(GradioNode):
    __slots__ = "children"

    def __init__(
        self,
        text: str | None = None,
        key: str | None = None,
        keywords: Dict[str, Any] | None = None,
    ):
        super().__init__(text, key, keywords)
        self.children: List[GradioNode] = []

    def add_child(self, child: GradioNode) -> None:
        self.children.append(child)

    def create(self) -> GradioBranchInstance:
        instance = self.create_instance()
        for child in self.children:
            with instance:
                child.create()
        return instance

    @abstractmethod
    def create_instance(self) -> GradioBranchInstance:
        pass


class GradioLeafNode(GradioNode):
    __slots__ = ()

    def __init__(
        self,
        text: str | None = None,
        key: str | None = None,
        keywords: Dict[str, Any] | None = None,
    ):
        super().__init__(text, key, keywords)
        self.xxyys = 1

    def create(self) -> GradioLeafInstance:
        return self.create_instance()

    @abstractmethod
    def create_instance(self) -> GradioLeafInstance:
        pass


class GradioNodeClassManager:
    __slots__ = "__node_classes"

    def __init__(self) -> None:
        self.__node_classes: Dict[str, Type[GradioNode]] = {}

    def create_branch_class(
        self,
        node_type: str,
        gradio_class: GradioBranchClass,
    ) -> None:
        self.__node_classes[node_type] = type(
            node_type,
            (GradioBranchNode,),
            {
                "create_instance": partial(
                    GradioNodeClassManager.__create_branch_instance,
                    gradio_class=gradio_class,
                )
            },
        )

    def create_leaf_class(
        self,
        node_type: str,
        gradio_class: GradioLeafClass,
        text_destination: str = "label",
    ) -> None:
        self.__node_classes[node_type] = type(
            node_type,
            (GradioLeafNode,),
            {
                "create_instance": partial(
                    GradioNodeClassManager.__create_leaf_instance,
                    gradio_class=gradio_class,
                    text_destination=text_destination,
                )
            },
        )

    def get_class(self, node_type: str) -> Type[GradioNode]:
        return self.__node_classes[node_type]

    @staticmethod
    def __create_branch_instance(
        _: GradioBranchNode,
        gradio_class: GradioBranchClass,
    ):
        return gradio_class()

    @staticmethod
    def __create_leaf_instance(
        node: GradioLeafNode,
        gradio_class: GradioLeafClass,
        text_destination: str,
    ):
        keywords: Dict[str, Any] = {text_destination: node.text}
        return gradio_class(**keywords)


class GradioDefaultNodeClassManager(GradioNodeClassManager):
    __slots__ = ()

    def __init__(self) -> None:
        super().__init__()
        self.create_default_classes()

    def create_default_classes(self):
        self.create_branch_class("Block", gradio.Blocks)
        self.create_branch_class("Tab", gradio.Tab)
        self.create_branch_class("Row", gradio.Row)
        self.create_branch_class("Column", gradio.Column)
        self.create_leaf_class("Display", gradio.Markdown, text_destination="value")
        self.create_leaf_class("Button", gradio.Button)
        self.create_leaf_class("Text", gradio.Textbox)
        self.create_leaf_class("TextArea", gradio.TextArea)
        self.create_leaf_class("Number", gradio.Number)
