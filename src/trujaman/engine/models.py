import io
import json
import shutil
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.request import Request, urlopen

from trujaman import __version__
from trujaman.paths import models_dir

INDEX_URL = "https://raw.githubusercontent.com/argosopentech/argospm-index/main/index.json"
TIMEOUT = 60
KEPT_FILES = {"metadata.json", "sentencepiece.model", "bpe.model"}


class ModelMissingError(RuntimeError):
    pass


@dataclass(frozen=True)
class ModelInfo:
    source: str
    target: str
    version: str
    url: str


def pair_dir(source: str, target: str) -> Path:
    return models_dir() / f"{source}_{target}"


def installed_pairs() -> list[tuple[str, str]]:
    root = models_dir()
    if not root.is_dir():
        return []
    pairs = []
    for entry in sorted(root.iterdir()):
        source, _, target = entry.name.partition("_")
        if target and (entry / "model" / "model.bin").is_file():
            pairs.append((source, target))
    return pairs


def parse_index(raw: list[dict[str, Any]]) -> list[ModelInfo]:
    models = []
    for item in raw:
        links = [link for link in item.get("links", []) if str(link).startswith("https://")]
        if links:
            models.append(
                ModelInfo(
                    str(item["from_code"]),
                    str(item["to_code"]),
                    str(item["package_version"]),
                    str(links[0]),
                )
            )
    return models


def download(url: str) -> bytes:
    request = Request(url, headers={"User-Agent": f"trujaman/{__version__}"})
    with urlopen(request, timeout=TIMEOUT) as response:
        return bytes(response.read())


def fetch_index() -> list[ModelInfo]:
    return parse_index(json.loads(download(INDEX_URL)))


def wanted(name: str) -> bool:
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts:
        return False
    return path.name in KEPT_FILES or (len(path.parts) > 1 and path.parts[0] == "model")


def extract(archive: zipfile.ZipFile, destination: Path) -> None:
    names = [n for n in archive.namelist() if not n.endswith("/")]
    root = next(
        (PurePosixPath(n).parent for n in names if PurePosixPath(n).name == "metadata.json"), None
    )
    if root is None:
        raise ValueError("the archive has no metadata.json")
    for name in names:
        relative = PurePosixPath(name).relative_to(root) if root.parts else PurePosixPath(name)
        if not wanted(str(relative)):
            continue
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(archive.read(name))


def install_model(source: str, target: str, index: list[ModelInfo] | None = None) -> Path:
    candidates = [m for m in (index or fetch_index()) if (m.source, m.target) == (source, target)]
    if not candidates:
        raise ModelMissingError(f"no model for {source} -> {target} in the Argos index")
    payload = download(candidates[0].url)
    final = pair_dir(source, target)
    final.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=final.parent) as scratch:
        staged = Path(scratch) / final.name
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            extract(archive, staged)
        if not (staged / "model" / "model.bin").is_file():
            raise ValueError("the archive has no model/model.bin")
        shutil.rmtree(final, ignore_errors=True)
        shutil.move(staged, final)
    return final
