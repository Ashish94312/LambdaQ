import json
import sys

from extractor.extractor import extract


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        text = f.read()
    print(json.dumps(extract(text), indent=2))
