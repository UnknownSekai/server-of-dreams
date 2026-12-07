from pathlib import Path

import yaml

_loaded = yaml.safe_load(
    (Path(__file__).resolve().parent.parent / "constants.yml").read_text(
        encoding="utf-8"
    )
)
constants: dict = _loaded if isinstance(_loaded, dict) else {}
