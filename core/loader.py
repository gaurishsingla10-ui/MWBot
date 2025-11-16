import json
import logging
from pathlib import Path

log = logging.getLogger("mwstats.loader")


class DataLoader:
    """
    Loads all JSON files from:

        data/ships
        data/subsystems
        data/aircraft

    and stores them in a flat dict: self.units
    """

    def __init__(self, root: str = "data"):
        self.root = Path(root)
        self.units: dict[str, dict] = {}
        self._load_all()

    def _load_dir(self, subdir: str, category: str) -> None:
        folder = self.root / subdir
        if not folder.is_dir():
            log.warning("[WARN] Missing folder: %s", folder)
            return

        for path in folder.glob("*.json"):
            try:
                with path.open("r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception as e:
                log.warning("[WARN] Failed to load %s: %s", path, e)
                continue

            if not isinstance(data, dict):
                continue

            # Tag category so embeds know what it is
            data["_category"] = category

            # Index by several keys; they all point to the same dict object
            keys = {
                data.get("hash"),
                data.get("id"),
                data.get("slug"),
                data.get("name"),
                path.stem,
            }

            for key in keys:
                if key:
                    self.units[str(key)] = data

    def _load_all(self) -> None:
        log.info("[INFO] Loading data from '%s'...", self.root)
        self._load_dir("ships", "ship")
        self._load_dir("subsystems", "subsystem")
        self._load_dir("aircraft", "aircraft")
        log.info("[INFO] Loaded %d units.", len(self.units))
