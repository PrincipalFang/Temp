import os

from .gradio.layout import GradioLayout


def entrance() -> None:
    file_path = os.path.join(os.path.dirname(__file__), "../layout/root.json")
    file_path = os.path.abspath(file_path)
    layout = GradioLayout()
    layout.load(file_path)
    print(layout.root)
