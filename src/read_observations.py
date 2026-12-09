from collections.abc import Iterator
from os import PathLike


def read_observations(
    path: str | PathLike[str],
) -> Iterator[tuple[str, str, int, int, float]]:
    """Последовательно выдаёт наблюдения из файла с разделителем `;`.

    Дата сохраняется как строка. Расстояние и диаметр преобразуются в целые
    числа, скорость - в число с плавающей точкой.

    Args:
        path: Путь к текстовому файлу с наблюдениями.

    Yields:
        tuple[str, str, int, int, float]: Кортеж `(name, date, distance, diameter, velocity)` с полями в исходном порядке.
    """
    with open(path, mode="r", encoding="utf-8") as observations_file:
        for line in observations_file:
            line = line.strip()

            if not line:
                continue

            name, date, distance, diameter, velocity = line.split(";")
            yield (
                name,
                date,
                int(distance),
                int(diameter),
                float(velocity),
            )


if __name__ == "__main__":
    path = "data/asteroids.txt"
    generator = read_observations(path)
    [print(i) for i in generator]
