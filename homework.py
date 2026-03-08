import pickle
from collections import UserDict
from datetime import datetime


class Field:
    def __init__(self, value):
        self.value = value


class Name(Field):
    pass


class Phone(Field):

    def __init__(self, value):
        if not value.isdigit() or len(value) != 10:
            raise ValueError("Phone must be 10 digits")
        super().__init__(value)


class Birthday(Field):

    def __init__(self, value):
        try:
            self.value = datetime.strptime(value, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Birthday format must be DD.MM.YYYY")

class Record:

    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    def remove_phone(self, phone):

        for p in self.phones:
            if p.value == phone:
                self.phones.remove(p)

    def edit_phone(self, old, new):

        for p in self.phones:
            if p.value == old:
                p.value = new
                return

        raise ValueError("Phone not found")

    def add_birthday(self, birthday):
        self.birthday = Birthday(birthday)

    def __str__(self):

        phones = ", ".join(p.value for p in self.phones)

        birthday = self.birthday.value.strftime("%d.%m.%Y") if self.birthday else "None"

        return f"{self.name.value}: {phones}, birthday: {birthday}"


class AddressBook(UserDict):

    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def delete(self, name):
        if name in self.data:
            del self.data[name]

    def get_upcoming_birthdays(self, days):

        today = datetime.today().date()
        result = []

        for record in self.data.values():

            if record.birthday:

                birthday = record.birthday.value.replace(year=today.year)

                if birthday < today:
                    birthday = birthday.replace(year=today.year + 1)

                if 0 <= (birthday - today).days <= days:
                    result.append(record)

        return result


def save_data(book, filename="addressbook.pkl"):

    with open(filename, "wb") as f:
        pickle.dump(book, f)


def load_data(filename="addressbook.pkl"):

    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        return AddressBook()


def parse_input(user_input):

    parts = user_input.split()

    command = parts[0].lower()
    args = parts[1:]

    return command, args


def add_contact(args, book):

    name, phone = args

    record = book.find(name)

    if record is None:

        record = Record(name)
        book.add_record(record)

    record.add_phone(phone)

    return "Contact added."


def change_contact(args, book):

    name, old_phone, new_phone = args

    record = book.find(name)

    if not record:
        return "Contact not found."

    record.edit_phone(old_phone, new_phone)

    return "Phone updated."


def show_phone(args, book):

    name = args[0]

    record = book.find(name)

    if not record:
        return "Contact not found."

    phones = ", ".join(p.value for p in record.phones)

    return phones


def show_all(book):

    if not book.data:
        return "Address book is empty."

    result = []

    for record in book.data.values():
        result.append(str(record))

    return "\n".join(result)


def add_birthday(args, book):

    name, birthday = args

    record = book.find(name)

    if not record:
        return "Contact not found."

    record.add_birthday(birthday)

    return "Birthday added."


def show_birthday(args, book):

    name = args[0]

    record = book.find(name)

    if not record or not record.birthday:
        return "Birthday not found."

    return record.birthday.value.strftime("%d.%m.%Y")


def birthdays(args, book):

    days = int(args[0])

    records = book.get_upcoming_birthdays(days)

    if not records:
        return "No upcoming birthdays."

    return "\n".join(str(r) for r in records)


def main():

    book = load_data()

    print("Welcome to the assistant bot!")

    while True:

        user_input = input("Enter command: ")

        command, args = parse_input(user_input)

        try:

            if command in ["close", "exit"]:

                save_data(book)

                print("Good bye!")
                break

            elif command == "hello":
                print("How can I help you?")

            elif command == "add":
                print(add_contact(args, book))

            elif command == "change":
                print(change_contact(args, book))

            elif command == "phone":
                print(show_phone(args, book))

            elif command == "all":
                print(show_all(book))

            elif command == "add-birthday":
                print(add_birthday(args, book))

            elif command == "show-birthday":
                print(show_birthday(args, book))

            elif command == "birthdays":
                print(birthdays(args, book))

            else:
                print("Invalid command.")

        except Exception as e:
            print("Error:", e)


if __name__ == "__main__":
    main()