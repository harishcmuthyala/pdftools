"""Light worker: page operations that need nothing but pypdf."""
from shared.runner import run_forever
from ops import merge, split, rotate

REGISTRY = {
    "merge": merge.run,
    "split": split.run,
    "rotate": rotate.run,
}

if __name__ == "__main__":
    run_forever("light", REGISTRY)
