import os
import csv
from datetime import datetime
from typing import List, Iterator, Optional, Any
from abc import ABC, abstractmethod

#ветка А


#ветка Б


class BaseEntity(ABC):

    def __init__(self, entity_id: int):
        self._entity_id = entity_id

    @abstractmethod
    def get_info(self) -> str:
        pass

    @property
    def entity_id(self) -> int:
        return self._entity_id

    def __repr__(self) -> str:
        return f"BaseEntity(id={self._entity_id})"


class RainfallRecord(BaseEntity):

    def __init__(self, record_id: int, latitude: float, longitude: float,
                 width: float, length: float, rainfall: float, datetime_str: str):
        super().__init__(record_id)

        self.__setattr__('latitude', latitude)
        self.__setattr__('longitude', longitude)
        self.__setattr__('width', width)
        self.__setattr__('length', length)
        self.__setattr__('rainfall', rainfall)
        self.__setattr__('datetime', datetime_str)

    def __setattr__(self, name: str, value: Any) -> None:

        if name == '_entity_id':

            super().__setattr__(name, value)
        elif name == 'latitude':
            if not (-90 <= value <= 90):
                raise ValueError(f"Широта должна быть в диапазоне [-90, 90], получено {value}")
            super().__setattr__(name, value)
        elif name == 'longitude':
            if not (-180 <= value <= 180):
                raise ValueError(f"Долгота должна быть в диапазоне [-180, 180]")
            super().__setattr__(name, value)
        elif name in ('width', 'length'):
            if value <= 0:
                raise ValueError(f"{name} должна быть положительной")
            super().__setattr__(name, value)
        elif name == 'rainfall':
            if value < 0:
                raise ValueError(f"Количество осадков не может быть отрицательным")
            super().__setattr__(name, value)
        elif name == 'datetime':

            try:
                datetime.strptime(value, "%Y-%m-%d %H:%M")
            except ValueError:
                raise ValueError(f"Неверный формат даты: {value}")
            super().__setattr__(name, value)
        else:
            super().__setattr__(name, value)

    def __str__(self) -> str:
        return (f"№{self.entity_id}: широта={self.latitude}, долгота={self.longitude}, "
                f"размер={self.width}x{self.length} км, "
                f"осадки={self.rainfall} мм/ч, время={self.datetime}")

    def __repr__(self) -> str:
        return (f"RainfallRecord({self.entity_id}, {self.latitude}, {self.longitude}, "
                f"{self.width}, {self.length}, {self.rainfall}, '{self.datetime}')")

    def __eq__(self, other: Any) -> bool:

        if not isinstance(other, RainfallRecord):
            return False
        return self.entity_id == other.entity_id

    def __hash__(self) -> int:

        return hash(self.entity_id)

    def get_info(self) -> str:

        return f"Запись об осадках: {self}"

    def to_dict(self) -> dict:

        return {
            "№": self.entity_id,
            "широта": self.latitude,
            "долгота": self.longitude,
            "ширина": self.width,
            "длина": self.length,
            "мм/ч": self.rainfall,
            "дата и время": self.datetime
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'RainfallRecord':

        return cls(
            record_id=data["№"],
            latitude=data["широта"],
            longitude=data["долгота"],
            width=data["ширина"],
            length=data["длина"],
            rainfall=data["мм/ч"],
            datetime_str=data["дата и время"]
        )


class SevereRainfallRecord(RainfallRecord):

    def __init__(self, record_id: int, latitude: float, longitude: float,
                 width: float, length: float, rainfall: float, datetime_str: str,
                 danger_level: str = "средний"):

        super().__init__(record_id, latitude, longitude, width, length, rainfall, datetime_str)
        self.danger_level = danger_level
        self.warning_issued = rainfall > 5.0

    def __str__(self) -> str:
        base_str = super().__str__()
        return f"{base_str} [уровень опасности: {self.danger_level.upper()}]"

    def __repr__(self) -> str:
        return (f"SevereRainfallRecord({self.entity_id}, {self.latitude}, {self.longitude}, "
                f"{self.width}, {self.length}, {self.rainfall}, '{self.datetime}', "
                f"'{self.danger_level}')")

    def get_info(self) -> str:

        warning = "Выдано предупреждение об опасных осадках" if self.warning_issued else "Осадки в пределах нормы"
        return f"{super().get_info()}\n  {warning}"

    def issue_warning(self) -> str:

        if self.rainfall > 5.0:
            return f"Опасность: {self.rainfall} мм/ч"
        elif self.rainfall > 3.0:
            return f"Внимание: {self.rainfall} мм/ч"
        else:
            return f"Безопасно: {self.rainfall} мм/ч"


class RainfallCollection:

    def __init__(self):
        self._records: List[RainfallRecord] = []

    def add(self, record: RainfallRecord) -> None:

        self._records.append(record)

    def remove(self, record_id: int) -> bool:

        for i, record in enumerate(self._records):
            if record.entity_id == record_id:
                self._records.pop(i)
                return True
        return False

    def get_all(self) -> List[RainfallRecord]:

        return self._records.copy()

    def clear(self) -> None:

        self._records.clear()

    def sort_by_datetime(self) -> List[RainfallRecord]:

        return sorted(self._records, key=lambda x: x.datetime)

    def sort_by_rainfall(self) -> List[RainfallRecord]:

        return sorted(self._records, key=lambda x: x.rainfall, reverse=True)

    def filter_by_rainfall(self, threshold: float) -> List[RainfallRecord]:

        return [record for record in self._records if record.rainfall > threshold]

    def __iter__(self) -> Iterator[RainfallRecord]:

        return RainfallIterator(self._records)

    def __len__(self) -> int:

        return len(self._records)

    def __getitem__(self, index: int) -> RainfallRecord:

        if isinstance(index, slice):
            return self._records[index]
        if index < 0 or index >= len(self._records):
            raise IndexError(f"Индекс {index} вне диапазона")
        return self._records[index]

    def __setitem__(self, index: int, value: RainfallRecord) -> None:

        if index < 0 or index >= len(self._records):
            raise IndexError(f"Индекс {index} вне диапазона")
        self._records[index] = value

    def __str__(self) -> str:

        if not self._records:
            return "Коллекция пуста"
        result = "Коллекция записей об осадках:\n"
        for record in self._records:
            result += f"  {record}\n"
        return result

    def records_generator(self):

        for record in self._records:
            yield record

    def high_rainfall_generator(self, threshold: float = 3.0):

        for record in self._records:
            if record.rainfall > threshold:
                yield record

    def date_range_generator(self, start_date: str, end_date: str):

        for record in self._records:
            if start_date <= record.datetime <= end_date:
                yield record

    def danger_level_generator(self):

        for record in self._records:
            if record.rainfall > 5.0:
                yield (record, "красный")
            elif record.rainfall > 3.0:
                yield (record, "желтый")
            else:
                yield (record, "зеленый")


class RainfallIterator:

    def __init__(self, records: List[RainfallRecord]):
        self._records = records
        self._index = 0

    def __iter__(self) -> 'RainfallIterator':
        return self

    def __next__(self) -> RainfallRecord:
        if self._index < len(self._records):
            result = self._records[self._index]
            self._index += 1
            return result
        raise StopIteration


class FileManager:

    @staticmethod
    def count_files_in_directory() -> None:

        folder_path = input("Введите путь к директории: ")

        if os.path.exists(folder_path):
            files = [f for f in os.listdir(folder_path)
                     if os.path.isfile(os.path.join(folder_path, f))]
            print(f"\nДиректория: {folder_path}")
            print(f"Всего файлов в директории: {len(files)}")
            print("\nСписок файлов:")
            for i, file in enumerate(files, 1):
                print(f"  {i}. {file}")
        else:
            print("Указанный путь не найден")
            FileManager.count_files_in_directory()

    @staticmethod
    def create_sample_data() -> List[RainfallRecord]:

        sample_records = [
            RainfallRecord(1, 54.32, 48.39, 10, 15, 2.5, "2024-10-15 08:00"),
            SevereRainfallRecord(2, 54.35, 48.42, 12, 18, 5.2, "2024-10-15 09:00", "высокий"),
            RainfallRecord(3, 54.28, 48.35, 8, 12, 0.0, "2024-10-15 10:00"),
            SevereRainfallRecord(4, 54.40, 48.45, 15, 20, 8.7, "2024-10-15 11:00", "критический"),
            RainfallRecord(5, 54.25, 48.30, 6, 10, 1.2, "2024-10-15 12:00"),
            RainfallRecord(6, 54.38, 48.41, 11, 16, 3.8, "2024-10-15 13:00"),
            RainfallRecord(7, 54.33, 48.38, 9, 14, 0.5, "2024-10-15 14:00"),
            SevereRainfallRecord(8, 54.42, 48.47, 14, 19, 6.3, "2024-10-15 15:00", "высокий"),
            RainfallRecord(9, 54.30, 48.36, 7, 11, 0.0, "2024-10-15 16:00"),
            RainfallRecord(10, 54.37, 48.43, 13, 17, 4.1, "2024-10-15 17:00"),
        ]
        return sample_records

    @staticmethod
    def create_csv(filename: str = "data.csv") -> None:

        sample_records = FileManager.create_sample_data()

        with open(filename, "w", encoding="utf-8", newline='') as f:
            fieldnames = ["№", "широта", "долгота", "ширина", "длина", "мм/ч", "дата и время"]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for record in sample_records:
                writer.writerow(record.to_dict())
        print(f"Файл {filename} успешно создан с примером данных")

    @staticmethod
    def load_data(filename: str = "data.csv") -> RainfallCollection:

        collection = RainfallCollection()

        with open(filename, "r", encoding="utf-8", newline='') as f:
            reader = csv.DictReader(f)
            for row in reader:

                row["№"] = int(row["№"])
                row["широта"] = float(row["широта"])
                row["долгота"] = float(row["долгота"])
                row["ширина"] = float(row["ширина"])
                row["длина"] = float(row["длина"])
                row["мм/ч"] = float(row["мм/ч"])

                if row["мм/ч"] > 5.0:
                    record = SevereRainfallRecord(
                        row["№"], row["широта"], row["долгота"],
                        row["ширина"], row["длина"], row["мм/ч"],
                        row["дата и время"], "высокий"
                    )
                else:
                    record = RainfallRecord.from_dict(row)
                collection.add(record)

        return collection

    @staticmethod
    def save_data(collection: RainfallCollection, filename: str = "data.csv") -> None:

        with open(filename, "w", encoding="utf-8", newline='') as f:
            fieldnames = ["№", "широта", "долгота", "ширина", "длина", "мм/ч", "дата и время"]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for record in collection.get_all():
                writer.writerow(record.to_dict())
        print("Данные успешно сохранены в файл.")


class RainfallApp:

    def __init__(self):
        self.collection = RainfallCollection()
        self.file_manager = FileManager()

    def run(self) -> None:

        if not os.path.exists("data.csv"):
            print("Файл data.csv не найден")
            self.file_manager.create_csv()

        self.collection = self.file_manager.load_data()

        running = True
        while running:
            self._show_menu()

            try:
                choice = int(input("Выберите пункт меню: "))
            except ValueError:
                print("Ошибка")
                continue

            match choice:
                case 1:
                    self._menu_count_files()
                case 2:
                    self._menu_display_all()
                case 3:
                    self._menu_sort_by_datetime()
                case 4:
                    self._menu_sort_by_rainfall()
                case 5:
                    self._menu_filter_by_rainfall()
                case 6:
                    self._menu_add_record()
                case 7:
                    self._menu_generator_demo()
                case 8:
                    self._menu_index_access()
                case 9:
                    self._menu_inheritance_demo()
                case 10:
                    print("\nВыход из программы")
                    running = False
                case _:
                    print("Ошибка")

    def _show_menu(self) -> None:

        print("Меню:")
        print("1. Подсчет количества файлов в директории")
        print("2. Вывод всех данных об осадках")
        print("3. Сортировка по дате и времени")
        print("4. Сортировка по количеству осадков")
        print("5. Фильтрация: осадки > заданного значения")
        print("6. Добавить новую запись")
        print("7. Демонстрация работы генераторов")
        print("8. Демонстрация доступа по индексу (__getitem__)")
        print("9. Демонстрация наследования")
        print("10. Сохранить данные и выйти")


    def _menu_count_files(self) -> None:

        print("\n1: Подсчет файлов в директории")
        self.file_manager.count_files_in_directory()

    def _menu_display_all(self) -> None:

        print("\n2: Вывод всех данных")
        if len(self.collection) == 0:
            print("Коллекция пуста")
        else:
            for record in self.collection:
                print(record)

    def _menu_sort_by_datetime(self) -> None:

        print("\n3: Сортировка по дате и времени")
        sorted_data = self.collection.sort_by_datetime()
        if sorted_data:
            for record in sorted_data:
                print(record)
        else:
            print("Коллекция пуста")

    def _menu_sort_by_rainfall(self) -> None:

        print("\n4: Сортировка по количеству осадков")
        sorted_data = self.collection.sort_by_rainfall()
        if sorted_data:
            for record in sorted_data:
                print(record)
        else:
            print("Коллекция пуста")

    def _menu_filter_by_rainfall(self) -> None:
        print("\n-Фильтрация по количеству осадков")
        try:
            threshold = float(input("Введите пороговое значение осадков (мм/ч): "))
            filtered_data = self.collection.filter_by_rainfall(threshold)
            if filtered_data:
                for record in filtered_data:
                    print(record)
            else:
                print(f"\nЗаписей с осадками > {threshold} мм/ч не найдено.")
        except ValueError:
            print("Ошибка: введите корректное число.")

    def _menu_add_record(self) -> None:

        print("\n6: Добавление новой записи")

        try:
            new_id = len(self.collection) + 1
            latitude = float(input("Введите широту: "))
            longitude = float(input("Введите долготу: "))
            width = float(input("Введите ширину (км): "))
            length = float(input("Введите длину (км): "))
            rainfall = float(input("Введите количество осадков (мм/ч): "))
            datetime_str = input("Введите дату и время (ГГГГ-ММ-ДД ЧЧ:ММ): ")

            if rainfall > 5.0:
                print("Обнаружены сильные осадки. Будет создана запись с уровнем опасности.")
                danger_level = input("Введите уровень опасности (низкий/средний/высокий/критический): ")
                new_record = SevereRainfallRecord(new_id, latitude, longitude,
                                                  width, length, rainfall, datetime_str,
                                                  danger_level)
            else:
                new_record = RainfallRecord(new_id, latitude, longitude,
                                            width, length, rainfall, datetime_str)

            self.collection.add(new_record)
            self.file_manager.save_data(self.collection)
            print("Запись успешно добавлена")
            print(f"Создана запись: {repr(new_record)}")

        except ValueError as e:
            print(f"Ошибка: {e}")

    def _menu_generator_demo(self) -> None:

        print("\n7: Демонстрация работы генераторов")

        print("\n1. Генератор всех записей:")
        for record in self.collection.records_generator():
            print(f"  {record}")

        print("\n2. Генератор записей с высоким уровнем осадков (>3.0 мм/ч):")
        for record in self.collection.high_rainfall_generator(3.0):
            print(f"  {record}")

        print("\n3. Генератор с анализом уровня опасности:")
        for record, level in self.collection.danger_level_generator():
            print(f"  {record.entity_id}: {level} уровень - {record.rainfall} мм/ч")

        print("\n4. Генератор диапазона дат (2024-10-15 10:00 до 2024-10-15 14:00):")
        for record in self.collection.date_range_generator("2024-10-15 10:00", "2024-10-15 14:00"):
            print(f"  {record}")

    def _menu_index_access(self) -> None:

        print("\n8: Демонстрация доступа по индексу (__getitem__)")

        if len(self.collection) == 0:
            print("Коллекция пуста")
            return

        print(f"Всего записей: {len(self.collection)}")

        print("\nДоступ к отдельным элементам:")
        for i in range(min(3, len(self.collection))):
            print(f"  Запись с индексом {i}: {self.collection[i]}")

        print("\nСрез первых 3 записей:")
        for record in self.collection[:3]:
            print(f"  {record}")

        print("\nПроверка работы __setitem__:")
        if len(self.collection) > 0:
            print(f"  До изменения: {self.collection[0]}")

    def _menu_index_access(self) -> None:

        print("\n8: Демонстрация доступа по индексу")

        if len(self.collection) == 0:
            print("Коллекция пуста")
            return

        print(f"Всего записей: {len(self.collection)}")

        print("\n1. Доступ к отдельным элементам")
        for i in range(min(3, len(self.collection))):
            print(f"   Индекс {i}: {self.collection[i]}")

        print("\n2. Срез первых 3 записей")
        for record in self.collection[:3]:
            print(f"   {record}")

        print("\n3. Демонстрация изменения по индексу")
        if len(self.collection) > 0:
            print(f"   до изменения: {self.collection[0]}")

            original = self.collection[0]

            test_record = RainfallRecord(
                record_id=original.entity_id,
                latitude=original.latitude + 1,
                longitude=original.longitude + 1,
                width=original.width,
                length=original.length,
                rainfall=original.rainfall,
                datetime_str=original.datetime
            )

            self.collection[0] = test_record
            print(f"   после изменения: {self.collection[0]}")


            self.collection[0] = original
            print(f"   после восстановления: {self.collection[0]}")

        print("\n4. Проверка обработки ошибок:")
        try:
            print(f"   Попытка доступа к индексу {len(self.collection) + 10}:")
            _ = self.collection[len(self.collection) + 10]
        except IndexError as e:
            print(f"   Ошибка: {e}")


def main():

    app = RainfallApp()
    app.run()


if __name__ == "__main__":
    main()
