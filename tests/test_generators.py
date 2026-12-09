from inspect import isgenerator, isgeneratorfunction
from pathlib import Path

import pytest

import src.read_observations as observations_module
from src.filter_asteroids import filter_asteroids
from src.read_observations import read_observations

OBSERVATIONS = (
    ("2026 AB1", "2026-01-10", 7_500_000, 100, 12.4),
    ("2026 CD2", "2026-01-12", 7_500_001, 450, 8.2),
    ("2026 EF3", "2026-01-15", 4_300_000, 99, 18.1),
    ("2026 GH4", "2026-02-02", 2_800_000, 1_250, 22.0),
)


class TrackingFile:
    """Итерируемый файловый объект для проверки построчного чтения."""

    def __init__(self, lines: tuple[str, ...]) -> None:
        self._lines = iter(lines)
        self.lines_read = 0

    def __enter__(self) -> "TrackingFile":
        return self

    def __exit__(self, *exc_info: object) -> None:
        return None

    def __iter__(self) -> "TrackingFile":
        return self

    def __next__(self) -> str:
        line = next(self._lines)
        self.lines_read += 1
        return line

    def read(self) -> str:
        raise AssertionError("read() не должен вызываться")

    def readlines(self) -> list[str]:
        raise AssertionError("readlines() не должен вызываться")


@pytest.fixture
def observations_file(tmp_path: Path) -> Path:
    """Создаёт файл с записями и пустыми строками."""
    path = tmp_path / "asteroids.txt"
    path.write_text(
        "\n"
        "2026 AB1;2026-01-10;7500000;100;12.4\n"
        "\n"
        "   \n"
        "2026 CD2;2026-01-12;7500001;450;8.2\n"
        "2026 EF3;2026-01-15;4300000;99;18.1\n"
        "2026 GH4;2026-02-02;2800000;1250;22.0\n",
        encoding="utf-8",
    )
    return path


def test_read_observations_is_a_lazy_generator(monkeypatch: pytest.MonkeyPatch) -> None:
    opened_paths = []
    tracked_file = TrackingFile(
        (
            "2026 AB1;2026-01-10;7500000;100;12.4\n",
            "2026 CD2;2026-01-12;7500001;450;8.2\n",
        )
    )

    def fake_open(
        path: str,
        mode: str = "r",
        encoding: str | None = None,
    ) -> TrackingFile:
        opened_paths.append(path)
        return tracked_file

    monkeypatch.setattr(observations_module, "open", fake_open, raising=False)

    assert isgeneratorfunction(read_observations)
    observations = read_observations("asteroids.txt")

    assert isgenerator(observations)
    assert opened_paths == []
    assert next(observations) == OBSERVATIONS[0]
    assert opened_paths == ["asteroids.txt"]
    assert tracked_file.lines_read == 1
    assert next(observations) == OBSERVATIONS[1]
    assert tracked_file.lines_read == 2
    with pytest.raises(StopIteration):
        next(observations)


def test_read_observations_yields_single_typed_records(
    observations_file: Path,
) -> None:
    observations = read_observations(observations_file)

    for expected in OBSERVATIONS:
        observation = next(observations)
        assert observation == expected
        assert isinstance(observation, tuple)
        assert isinstance(observation[0], str)
        assert isinstance(observation[1], str)
        assert isinstance(observation[2], int)
        assert isinstance(observation[3], int)
        assert isinstance(observation[4], float)

    with pytest.raises(StopIteration):
        next(observations)


def test_generator_is_not_indexable_or_sized(observations_file: Path) -> None:
    observations = read_observations(observations_file)

    with pytest.raises(TypeError):
        observations[0]
    with pytest.raises(TypeError):
        len(observations)

    assert next(observations) == OBSERVATIONS[0]


def test_printing_generator_object_does_not_print_its_records(
    observations_file: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    observations = read_observations(observations_file)

    print(observations)

    assert "2026 AB1" not in capsys.readouterr().out
    assert next(observations) == OBSERVATIONS[0]


def test_generator_is_one_shot(observations_file: Path) -> None:
    observations = read_observations(observations_file)

    assert tuple(observations) == OBSERVATIONS
    assert tuple(observations) == ()


def test_filter_accepts_generator_input_and_preserves_order() -> None:
    observations = (observation for observation in OBSERVATIONS)
    filtered = filter_asteroids(
        observations,
        min_diameter=100,
        max_distance=7_500_000,
    )

    assert isgeneratorfunction(filter_asteroids)
    assert isgenerator(filtered)
    assert tuple(filtered) == (OBSERVATIONS[0], OBSERVATIONS[3])
    assert tuple(filtered) == ()


def test_filter_yields_incrementally_and_stops_at_exhaustion() -> None:
    consumed = []

    def source():
        for observation in (OBSERVATIONS[0], OBSERVATIONS[3]):
            consumed.append(observation)
            yield observation

    filtered = filter_asteroids(
        source(),
        min_diameter=100,
        max_distance=7_500_000,
    )

    assert consumed == []
    assert next(filtered) == OBSERVATIONS[0]
    assert consumed == [OBSERVATIONS[0]]
    assert next(filtered) == OBSERVATIONS[3]
    assert consumed == [OBSERVATIONS[0], OBSERVATIONS[3]]
    with pytest.raises(StopIteration):
        next(filtered)
