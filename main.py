from pathlib import Path

from src.filter_asteroids import filter_asteroids
from src.read_observations import read_observations

DATA_FILE = Path(__file__).resolve().parent / "data" / "asteroids.txt"


def read_positive_integer(prompt: str) -> int:
    """Запрашивает у пользователя положительное целое число."""

    while True:
        try:
            value = int(input(prompt).strip())
        except ValueError:
            print("Ошибка: необходимо ввести целое число.")
            continue

        if value <= 0:
            print("Ошибка: значение должно быть больше нуля.")
            continue

        return value


def format_asteroid_data(asteroid: tuple[str, str, int, int, float]) -> str:
    """Формирует текстовое представление записи об астероиде."""

    name, observation_date, distance, diameter, velocity = asteroid

    return (
        f"{name}\nДата: {observation_date}\nРасстояние: {distance:,} км\n".replace(",", " ")
        + f"Диаметр: {diameter} м\n"
        f"Скорость: {velocity:.1f} км/с\n"
    )


def main():
    min_diameter = read_positive_integer("Минимальный диаметр (м): ")
    max_distance = read_positive_integer("Максимальное расстояние (км): ")

    asteroids_generator = read_observations(DATA_FILE)
    filter_asteroids_generator = filter_asteroids(asteroids_generator, min_diameter, max_distance)

    counter = 0
    for asteroid in filter_asteroids_generator:
        print(format_asteroid_data(asteroid))
        counter += 1

    print(f"Найдено астероидов: {counter}")


if __name__ == "__main__":
    main()
