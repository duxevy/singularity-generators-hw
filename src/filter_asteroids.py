from collections.abc import Iterable, Iterator


def filter_asteroids(
    observations: Iterable[tuple[str, str, int, int, float]],
    min_diameter: int,
    max_distance: int,
) -> Iterator[tuple[str, str, int, int, float]]:
    """Отбирает наблюдения по диаметру и расстоянию до Земли.

    Записи обрабатываются по одной, без изменения их исходного порядка.

    Args:
        observations: Итерируемый объект с записями вида
            `(name, date, distance, diameter, velocity)`.
        min_diameter: Минимальный диаметр астероида в метрах включительно.
        max_distance: Максимальное расстояние до Земли в километрах включительно.

    Yields:
        tuple[str, str, int, int, float]: Исходная запись, если её диаметр не
            меньше `min_diameter`, а расстояние не больше `max_distance`.
    """
    for observation in observations:
        if observation[3] >= min_diameter and observation[2] <= max_distance:
            yield observation
