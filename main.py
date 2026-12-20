import time

from src.aeroplane import Aeroplane
from src.api import AeroplanesAPI
from src.config import DBConfig
from src.db_creator import DBCreator
from src.db_loader import DBLoader
from src.db_manager import DBManager

COUNTRIES = [
    "Germany",
    "Spain",
    "Italy",
    "Poland",
    "Switzerland",
    "Netherlands",
    "Austria",
    "Belgium",
    "Czechia",
    "Denmark",
]


def collect_data(
    api: AeroplanesAPI, countries: list[str], pause: float = 1.5
) -> tuple[dict[str, list[float]], dict[str, list[Aeroplane]]]:
    """Function for getting bounding boxes and aeroplanes for the countries.

    Args:
        api: API client for nominatim and opensky.
        countries: Country names to scan.
        pause: Pause between requests in seconds.

    Returns:
        Bounding boxes by country and parsed aeroplanes by country.
    """
    boxes: dict[str, list[float]] = {}
    aeroplanes: dict[str, list[Aeroplane]] = {}
    for country in countries:
        try:
            raw = api.get_aeroplanes(country)
            boxes[country] = list(api.bounding_box)
            aeroplanes[country] = Aeroplane.cast_to_object_list(raw)
        except (ConnectionError, ValueError) as error:
            print(f"{country}: пропущено ({error})")
            continue
        print(f"{country}: {len(aeroplanes[country])} самолетов")
        time.sleep(pause)
    return boxes, aeroplanes


def show_results(manager: DBManager, keyword: str) -> None:
    """Function for printing the results of all DBManager methods.

    Args:
        manager: Database manager.
        keyword: Substring to search in callsigns.
    """
    print("\nСтраны и количество самолетов:")
    for row in manager.get_countries_and_aeroplanes_count():
        print(f"  {row['name']}: {row['aeroplanes_count']}")

    aeroplanes = manager.get_all_aeroplanes()
    print(f"\nВсего самолетов: {len(aeroplanes)}")
    for row in aeroplanes[:10]:
        print(
            f"  {row['icao24']} {row['callsign']} ({row['origin_country']}) — "
            f"{row['airspace_country']}, {row['velocity']} м/с"
        )

    print(f"\nСредняя скорость: {manager.get_avg_speed():.2f} м/с")

    faster = manager.get_aeroplanes_with_higher_speed()
    print(f"\nСамолеты быстрее средней скорости: {len(faster)}")
    for row in faster[:10]:
        print(f"  {row['callsign']} — {row['velocity']} м/с")

    found = manager.get_aeroplanes_with_keyword(keyword)
    print(f"\nСамолеты с «{keyword}» в позывном: {len(found)}")
    for row in found[:10]:
        print(f"  {row['callsign']} ({row['origin_country']})")


def main() -> None:
    """Function for creating the database, loading data and showing the results."""
    config = DBConfig.from_env()
    creator = DBCreator(config)
    creator.create_database()
    creator.create_tables()

    api = AeroplanesAPI()
    boxes, aeroplanes = collect_data(api, COUNTRIES)

    loader = DBLoader(config)
    country_ids = loader.load_countries(boxes)
    for country, items in aeroplanes.items():
        loader.load_aeroplanes(country_ids[country], items)

    try:
        keyword = input("Поиск по позывному [ACA]: ").strip() or "ACA"
    except EOFError:
        keyword = "ACA"
    show_results(DBManager(config), keyword)


if __name__ == "__main__":
    main()
