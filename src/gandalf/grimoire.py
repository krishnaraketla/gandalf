"""The Grimoire: the registry on disk. One folder per app, holding its card, its atlas and its runes."""

from pathlib import Path

import yaml

from .app import App
from .engine.atlas import Atlas
from .engine.rune import Rune


class Grimoire:
    def __init__(self, root: Path):
        self.root = Path(root)

    def add(self, app: App) -> None:
        self._write(self.root / app.name / "app.yaml", app)

    def app(self, name: str) -> App:
        return App(**yaml.safe_load((self.root / name / "app.yaml").read_text()))

    def apps(self) -> list[App]:
        return [self.app(card.parent.name) for card in sorted(self.root.glob("*/app.yaml"))]

    def save_atlas(self, atlas: Atlas) -> None:
        self._write(self.root / atlas.app / "atlas.yaml", atlas)

    def atlas(self, name: str) -> Atlas:
        return Atlas(**yaml.safe_load((self.root / name / "atlas.yaml").read_text()))

    def save(self, rune: Rune) -> None:
        self._write(self.root / rune.app / "runes" / f"{rune.name}.yaml", rune)

    def runes(self, app_name: str, status: str | None = None) -> list[Rune]:
        files = sorted((self.root / app_name / "runes").glob("*.yaml"))
        runes = [Rune(**yaml.safe_load(file.read_text())) for file in files]
        return [rune for rune in runes if status in (None, rune.status)]

    @staticmethod
    def _write(path: Path, model) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(yaml.safe_dump(model.model_dump(), sort_keys=False, allow_unicode=True))
