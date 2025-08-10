import argparse

from .entrance import entrance

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", default="entrance")
    namespace = parser.parse_args()
    match namespace.run:
        case "entrance":
            entrance()
