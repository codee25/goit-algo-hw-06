from collections import UserDict
from datetime import datetime, timedelta


class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


class Name(Field):
    pass


class Phone(Field):
    def __init__(self, value):
        if not self.validate(value):
            raise ValueError("Phone number must contain exactly 10 digits.")
        super().__init__(value)

    @staticmethod
    def validate(value):
        return value.isdigit() and len(value) == 10


class Birthday(Field):
    def __init__(self, value):
        try:
            # Додайте перевірку коректності даних
            # та перетворіть рядок на об'єкт datetime
            day, month, year = map(int, value.split("."))
            if not (1 <= day <= 31 and 1 <= month <= 12 and year > 0):
                raise ValueError
            self.value = datetime(year, month, day)
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")


class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone_number):
        phone = Phone(phone_number)
        self.phones.append(phone)

    def remove_phone(self, phone_number):
        phone = self.find_phone(phone_number)
        if phone:
            self.phones.remove(phone)

    def edit_phone(self, old_number, new_number):
        old_phone = self.find_phone(old_number)
        if not old_phone:
            raise ValueError("Old phone number not found.")

        # Перевіряємо новий номер
        new_phone = Phone(new_number)

        # Замінюємо
        index = self.phones.index(old_phone)
        self.phones[index] = new_phone

    def find_phone(self, phone_number):
        for phone in self.phones:
            if phone.value == phone_number:
                return phone
        return None

    def __str__(self):
        return f"Contact name: {self.name.value}, phones: {'; '.join(p.value for p in self.phones)}"

    # Функціонал Birthday

    def add_birthday(self, birthday_str):
        self.birthday = Birthday(birthday_str)

    def show_birthday(self):
        if self.birthday:
            return self.birthday.value.strftime("%Y.%m.%d")
        return "Birthday not set."

    def birthdays(self):
        return self.birthday


class AddressBook(UserDict):
    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def delete(self, name):
        if name in self.data:
            del self.data[name]

    def __str__(self):
        return "\n".join(str(record) for record in self.data.values())

    # Функціонал автоперевірки
    def get_upcoming_birthdays(self):
        upcoming_birthdays = []
        today = datetime.today().date()

        end_date = today + timedelta(days=7)

        for record in self.data.values():
            # Пропускаємо контакти без дня народження
            if record.birthday is None:
                continue

            # Отримуємо день народження (дату народження без року)
            birthday_date = record.birthday.value.date()

            # Замінюємо рік на поточний рік для порівняння
            this_year_birthday = birthday_date.replace(year=today.year)

            # Якщо день народження уже пройшов у цьому році, перевіряємо наступний рік
            if this_year_birthday < today:
                this_year_birthday = birthday_date.replace(year=today.year + 1)

            # Перевіряємо, чи день народження припадає на наступні 7 днів
            if today <= this_year_birthday <= end_date:
                # Визначаємо дату привітання
                congratulation_date = this_year_birthday

                # Якщо день народження припадає на вихідний (5 - субота, 6 - неділя)
                if congratulation_date.weekday() == 5:  # субота
                    congratulation_date += timedelta(days=2)  # переносимо на понеділок
                elif congratulation_date.weekday() == 6:  # неділя
                    congratulation_date += timedelta(days=1)  # переносимо на понеділок

                upcoming_birthdays.append(
                    {
                        "name": record.name.value,
                        "birthday": congratulation_date.strftime("%Y.%m.%d"),
                    }
                )

        return upcoming_birthdays


book = AddressBook()

john_record = Record("John")
john_record.add_phone("1234567890")
john_record.add_phone("5555555555")

book.add_record(john_record)

jane_record = Record("Jane")
jane_record.add_phone("9876543210")
book.add_record(jane_record)

print(book)

john = book.find("John")
john.edit_phone("1234567890", "1112223333")

print(john)  # Виведення: Contact name: John, phones: 1112223333; 5555555555

found_phone = john.find_phone("5555555555")
print(f"{john.name}: {found_phone}")  # Виведення: John: 5555555555

book.delete("Jane")

john_birthday = Record("John Birthday")
john_birthday.add_phone("1234567890")
john_birthday.add_birthday("15.12.1990")  # День народження на 15 грудня
book.add_record(john_birthday)

jane_birthday = Record("Jane Birthday")
jane_birthday.add_phone("9876543210")
jane_birthday.add_birthday("20.12.1985")  # День народження на 20 грудня
book.add_record(jane_birthday)

print("\nДні народження на наступні 7 днів:")
upcoming = book.get_upcoming_birthdays()
for contact in upcoming:
    print(f"{contact['name']}: {contact['birthday']}")
