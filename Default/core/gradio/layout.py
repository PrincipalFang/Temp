import json
import os
from typing import Any, Dict, List


class GradioLayoutError(Exception):
    __slots__ = "message"

    def __init__(self, message: str) -> None:
        self.message: str = message

    def __str__(self) -> str:
        return f"Gradio Layout Error: {self.message}"


class GradioLayout:
    __slots__ = "root"
    DEFAULT_KEYS: List[str] = ["type", "text", "key", "keywords", "children"]
    file_path_list: List[str] = []

    def __init__(
        self,
    ) -> None:
        self.root: Dict[str, Any] = {}

    def load(self, root_file_path: str) -> bool:
        self.__initialize_file_path_list()
        try:
            self.root = self.__load_recursively(root_file_path)
        except GradioLayoutError as error:
            print(error)
            return False
        return True

    def get(self) -> Dict[str, Any]:
        return self.root

    @classmethod
    def __load_recursively(cls, file_path: str) -> Dict[str, Any]:
        cls.__add_file_path(file_path)
        with open(file_path, "r", encoding="utf-8") as file:
            layout = json.load(file)
        cls.__organize_recursively(layout, file_path)
        return layout

    @classmethod
    def __organize_recursively(cls, layout: Any, file_path: str) -> None:
        if not isinstance(layout, Dict):
            raise GradioLayoutError("Node Must be a Dictionary.")
        to_move = []
        for key in layout:
            if key not in cls.DEFAULT_KEYS:
                to_move.append(key)
        if to_move:
            if not "keywords" in layout:
                layout["keywords"] = {}
            for key in to_move:
                layout["keywords"][key] = layout[key]
                del layout[key]
        if not "type" in layout:
            raise GradioLayoutError('Key Word "type" is Mandatory.')
        if not "children" in layout:
            return
        children = layout["children"]
        if not isinstance(children, List):
            raise GradioLayoutError("Children Must be a List.")
        for index in range(len(children)):
            child = children[index]
            if isinstance(child, Dict):
                cls.__organize_recursively(child, file_path)
            elif isinstance(child, str):
                child_file_path = os.path.join(os.path.dirname(file_path), f"{child}.json")
                child_file_path = os.path.abspath(child_file_path)
                children[index] = cls.__load_recursively(child_file_path)
            else:
                raise GradioLayoutError("Child Must be a Dictionary or String.")

    @classmethod
    def __initialize_file_path_list(cls) -> None:
        cls.file_path_list = []

    @classmethod
    def __add_file_path(cls, file_path: str) -> None:
        if file_path in cls.file_path_list:
            raise GradioLayoutError("Reference Repetition Detected.")
        cls.file_path_list.append(file_path)
