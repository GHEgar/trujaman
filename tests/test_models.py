import io
import zipfile
from pathlib import Path

import pytest

from trujaman.engine.models import extract, installed_pairs, parse_index, wanted


def archive_with(names: dict[str, bytes]) -> zipfile.ZipFile:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, data in names.items():
            archive.writestr(name, data)
    return zipfile.ZipFile(io.BytesIO(buffer.getvalue()))


def test_extract_keeps_only_what_the_engine_needs(tmp_path: Path) -> None:
    archive = archive_with(
        {
            "translate-es_en-1_9/metadata.json": b"{}",
            "translate-es_en-1_9/model/model.bin": b"bin",
            "translate-es_en-1_9/bpe.model": b"bpe",
            "translate-es_en-1_9/stanza/big.pt": b"x",
            "translate-es_en-1_9/README.md": b"x",
        }
    )
    extract(archive, tmp_path)
    kept = sorted(p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*") if p.is_file())
    assert kept == ["bpe.model", "metadata.json", "model/model.bin"]


def test_extract_rejects_an_archive_without_metadata(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="metadata.json"):
        extract(archive_with({"model/model.bin": b"x"}), tmp_path)


def test_wanted_refuses_paths_that_escape() -> None:
    assert not wanted("../model/model.bin")
    assert not wanted("/model/model.bin")
    assert wanted("model/model.bin")


def test_index_keeps_only_https_links() -> None:
    raw = [
        {
            "from_code": "en",
            "to_code": "es",
            "package_version": "1.0",
            "links": ["ipfs://x", "https://host/en_es.argosmodel"],
        },
        {"from_code": "xx", "to_code": "yy", "package_version": "1.0", "links": ["ipfs://x"]},
    ]
    models = parse_index(raw)
    assert [(m.source, m.target, m.url) for m in models] == [
        ("en", "es", "https://host/en_es.argosmodel")
    ]


def test_installed_pairs_needs_the_model_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    (tmp_path / "trujaman" / "models" / "en_es" / "model").mkdir(parents=True)
    (tmp_path / "trujaman" / "models" / "en_es" / "model" / "model.bin").write_bytes(b"x")
    (tmp_path / "trujaman" / "models" / "fr_en").mkdir(parents=True)
    assert installed_pairs() == [("en", "es")]
