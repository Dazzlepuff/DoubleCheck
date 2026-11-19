"""Exercise dataset validation with small local fixtures; no Kaggle credentials."""

from contextlib import closing
import sqlite3

from PIL import Image
import pytest

from doublecheck import setup


@pytest.fixture
def dataset(tmp_path):
    images = tmp_path / "data"
    images.mkdir()
    for image_id in range(2):
        Image.new("RGB", (16, 16)).save(images / f"{image_id}.png")
    with closing(sqlite3.connect(tmp_path / "dataset.db")) as db, db:
        db.executescript(
            "CREATE TABLE piece (img_id, piece_name, xmin, ymin, xmax, ymax);"
            "CREATE TABLE board (img_id, square, x, y);"
        )
        for image_id in range(2):
            db.execute("INSERT INTO piece VALUES (?, 'white-pawn', 0, 0, 1, 1)", (image_id,))
            db.executemany("INSERT INTO board VALUES (?, ?, 0, 0)",
                           [(image_id, square) for square in ("a1", "a8", "h1", "h8")])
    return tmp_path


def test_complete_dataset_is_read_without_modification(dataset):
    database = dataset / "dataset.db"
    before = database.read_bytes()
    assert setup.validate_dataset(dataset, expected_images=2) == dataset.resolve()
    assert database.read_bytes() == before


def test_partial_download_is_rejected(dataset):
    (dataset / "data/1.png").unlink()
    with pytest.raises(ValueError, match="found 1"):
        setup.validate_dataset(dataset, expected_images=2)


def test_missing_database_is_not_created(dataset):
    (dataset / "dataset.db").unlink()
    with pytest.raises(ValueError, match="Missing annotation database"):
        setup.validate_dataset(dataset, expected_images=2)
    assert not (dataset / "dataset.db").exists()


def test_annotation_ids_must_match_images(dataset):
    with closing(sqlite3.connect(dataset / "dataset.db")) as db, db:
        db.execute("UPDATE board SET img_id=99 WHERE img_id=1")
    with pytest.raises(ValueError, match="image IDs do not match"):
        setup.validate_dataset(dataset, expected_images=2)


def test_missing_corner_is_rejected(dataset):
    with closing(sqlite3.connect(dataset / "dataset.db")) as db, db:
        db.execute("DELETE FROM board WHERE img_id=1 AND square='h8'")
    with pytest.raises(ValueError, match="four labeled board corners"):
        setup.validate_dataset(dataset, expected_images=2)


def test_wrong_schema_is_rejected(dataset):
    with closing(sqlite3.connect(dataset / "dataset.db")) as db, db:
        db.execute("DROP TABLE piece")
    with pytest.raises(sqlite3.DatabaseError):
        setup.validate_dataset(dataset, expected_images=2)


def test_download_uses_pinned_version_and_validates(monkeypatch, dataset):
    import kagglehub

    calls = []

    def download(handle, **kwargs):
        calls.append((handle, kwargs))
        return str(dataset)

    monkeypatch.setattr(kagglehub, "dataset_download", download)
    validate = setup.validate_dataset
    monkeypatch.setattr(setup, "validate_dataset", lambda path: validate(path, expected_images=2))
    destination = dataset.with_name(dataset.name + "-installed")
    assert setup.download_dataset(destination, force=True) == destination.resolve()
    assert calls == [(setup.DATASET, {"force_download": True})]
    assert (destination / ".doublecheck-source").read_text().strip() == setup.DATASET


def test_download_retries_connection_errors_and_restores_cache(monkeypatch, dataset):
    import kagglehub
    import os
    import requests

    monkeypatch.setenv("KAGGLEHUB_CACHE", "original-cache")
    attempts = []

    def download(handle, **kwargs):
        attempts.append(kwargs["force_download"])
        if len(attempts) == 1:
            raise requests.ConnectionError("dropped")
        return str(dataset)

    monkeypatch.setattr(kagglehub, "dataset_download", download)
    monkeypatch.setattr(setup.time, "sleep", lambda seconds: None)
    validate = setup.validate_dataset
    monkeypatch.setattr(setup, "validate_dataset", lambda path: validate(path, expected_images=2))
    setup.download_dataset(dataset.with_name(dataset.name + "-installed"), force=True)
    assert attempts == [True, False]
    assert os.environ["KAGGLEHUB_CACHE"] == "original-cache"


def test_existing_data_is_reused_without_network(monkeypatch, dataset):
    import kagglehub

    monkeypatch.setattr(kagglehub, "dataset_download", lambda *a, **k: pytest.fail("Unexpected download"))
    validate = setup.validate_dataset
    monkeypatch.setattr(setup, "validate_dataset", lambda path: validate(path, expected_images=2))
    assert setup.download_dataset(dataset) == dataset.resolve()


def test_skip_data_never_downloads(monkeypatch):
    monkeypatch.setattr(setup, "check_environment", lambda: None)
    monkeypatch.setattr(setup, "download_dataset", lambda *a, **k: pytest.fail("Unexpected download"))
    assert setup.main(["--skip-data"]) == 0


def test_failed_setup_has_nonzero_exit_status(monkeypatch, tmp_path):
    monkeypatch.setattr(setup, "check_environment", lambda: None)
    assert setup.main(["--check-only", "--data-dir", str(tmp_path)]) == 1
