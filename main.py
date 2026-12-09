from pathlib import Path

from src.filter_asteroids import filter_asteroids
from src.read_observations import read_observations

DATA_FILE = Path(__file__).resolve().parent / "data" / "asteroids.txt"


def format_asteroid_data(asteroid: tuple[str, str, int, int, float]) -> str:
    """Формирует текстовое представление записи об астероиде."""

    name, observation_date, distance, diameter, velocity = asteroid

    return (
        f"{name}\nДата: {observation_date}\nРасстояние: {distance:,} км\n".replace(",", " ")
        + f"Диаметр: {diameter} м\n"
        f"Скорость: {velocity:.1f} км/с\n"
    )


def main():
    min_diameter = int(input("Минимальный диаметр (м): ").strip())
    max_distance = int(input("Максимальное расстояние (км): ").strip())

    asteroids_generator = read_observations(DATA_FILE)
    filter_asteroids_generator = filter_asteroids(asteroids_generator, min_diameter, max_distance)

    counter = 0
    for asteroid in filter_asteroids_generator:
        print(format_asteroid_data(asteroid))
        counter += 1

    print(f"Найдено астероидов: {counter}")


if __name__ == "__main__":
    main()
