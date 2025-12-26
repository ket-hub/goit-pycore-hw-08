import pickle
from collections import UserDict
from datetime import datetime, date, timedelta


welcome_banner = '''
  ___      _       _          _    _           _   
 | _ ) ___| |_    /_\   _____(_)__| |_ ___ _ _| |_ 
 | _ \/ _ \  _|  / _ \ (_-<_-< (_-<  _/ -_) ' \  _|
 |___/\___/\__| /_/ \_\/__/__/_/__/\__\___|_||_\__|
'''
print(welcome_banner)


class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Name(Field):
    pass               

class Phone(Field):
    def __init__(self, value):
        if not value.isdigit():
            raise ValueError("Phone must contain only digits")
        if len(value) != 10:
            raise ValueError("Incorrect format of phone-number")
        else:
            super().__init__(value)
         
class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone_value):
        self.phones.append(Phone(phone_value))

    # def add_birthday(self, value):
    #     self.birthday = Birthday(value)


    def set_birthday(self, value):
        self.birthday = Birthday(value)

    def get_birthday(self):
        return self.birthday.to_date() if self.birthday else None
    
    def remove_phone(self, phone):
        phone_object = self.find_phone(phone)
        if phone_object in self.phones:
            self.phones.remove(phone_object)
        else:
            raise ValueError(f"Phone {phone} not found")

    def edit_phone(self, old_phone, new_phone):
        phone_object = self.find_phone(old_phone)
        if phone_object in self.phones:
            index = self.phones.index(phone_object)
            self.phones[index] = Phone(new_phone)
        else:
            raise ValueError(f"Phone {old_phone} not found")

    def find_phone(self, phone_value):
        return next((phone_object for phone_object in self.phones if phone_object.value == phone_value), None)
    

    def __str__(self):
        return f"Contact name: {self.name.value}, phones: {'; '.join(str(phone) for phone in self.phones)}"


class Birthday(Field):
    def __init__(self, value:str):
        try:
            datetime.strptime(value, "%d.%m.%Y").date()
            self.value = value
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")
        
    def __str__(self):
        return self.value
    

    def to_date(self) -> date:
        return datetime.strptime(self.value, "%d.%m.%Y").date()

class AddressBook(UserDict):
    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name: str):
        return self.data.get(name)

    def delete(self, name):
        self.data.pop(name, None)

    def string_to_date(self, date_str):  
        date_obj = datetime.strptime(date_str, "%Y.%m.%d").date()  
        return date_obj.strftime("%Y.%m.%d")

    def prepare_user_list(self, user_data):  
        return [{"name": user["name"], "birthday": self.string_to_date(user["birthday"])} for user in user_data]

    def find_next_weekday(self, start_date, weekday):
        days_ahead = weekday - start_date.weekday()
        if days_ahead <= 0:
            days_ahead += 7
        return start_date + timedelta(days=days_ahead)  

    def adjust_for_weekend(self, birthday):  
        if birthday.weekday() >= 5:  
            return self.find_next_weekday(birthday, 0)  
        return birthday

    def get_upcoming_birthdays(self, users, days=7):
        upcoming_birthdays = []
        today = date.today()
        end_date = today + timedelta(days=days)

        for user in users:
            birthday_this_year = user["birthday"].replace(year=today.year)

            
            if birthday_this_year < today:
                birthday_this_year = birthday_this_year.replace(year=today.year + 1)

            
            if today <= birthday_this_year <= end_date:
                adjusted_birthday = self.adjust_for_weekend(birthday_this_year)
                upcoming_birthdays.append({"name": user["name"], "birthday": adjusted_birthday})

        return upcoming_birthdays


    def save_data(book, filename="addressbook.pkl"):
        with open(filename, "wb") as f:
            pickle.dump(book, f)

    def load_data(filename="addressbook.pkl"):
        try:
            with open(filename, "rb") as f:
                return pickle.load(f)
        except FileNotFoundError:
            return AddressBook()

    
    def __str__(self):
        contacts = [str(record) for record in self.data.values()]
        return "Addressbook:\n" + "\n".join(contacts)




def parse_input(user_input):
    cmd, *args = user_input.strip().split()
    return cmd.lower(), args

def input_error(func):
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except IndexError:
            return "Error: Missing arguments."
        except ValueError as ve:
            return f"Error: {ve}"
        except KeyError as ke:
            return f"Error: {ke}"
        except AttributeError as ae:
            return f"Error: No contact found with name {ae}"
    return wrapper


@input_error
def add_contact(args, book: AddressBook):
    name, phone, *_ = args
    record = book.find(name)
    message = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    if phone:
        record.add_phone(phone)
    return message


@input_error
def add_birthday(args, book: AddressBook):
    if len(args) < 2:
        return "Usage: add-birthday <name> <DD.MM.YYYY>"

    name = args[0]
    birthday = args[1]

    record = book.find(name)
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added with birthday."
    else:
        message = "Birthday updated."

    record.set_birthday(birthday)
    return message





@input_error
def show_birthday(args, book: AddressBook):
    if len(args) < 1:
        return "Usage: show-birthday <name>"

    name = args[0]
    record = book.find(name)
    return f"Birthday for {name} set to {record.birthday.to_date()}."

@input_error
def birthdays(args, book: AddressBook):
    users = [{"name": r.name.value, "birthday": r.birthday.to_date()} 
        for r in book.data.values() if r.birthday]
    upcoming = book.get_upcoming_birthdays(users)
    if not upcoming:
        return "No upcoming birthdays."
    return "\n".join(f"{u['name']}: {u['birthday'].strftime('%d.%m.%Y')}" for u in upcoming)



def show_all_contacts(book: AddressBook):
    if not book.data:
        return "No contacts found."
    
    result = []
    for name, record in book.data.items():
        phones = "; ".join(str(phone) for phone in record.phones)
        birthday = record.birthday.to_date() if record.birthday else "N/A"
        result.append(f"Contact name: {name}, phones: {phones}, birthday: {birthday}")
    
    return "\n".join(result)
    
@input_error
def change_contact(args, book: AddressBook):
    if len(args) != 3:
        return "Usage: change <name> <old_phone> <new_phone>"

    name, old_phone, new_phone = args
    record = book.find(name)

    try:
        record.edit_phone(old_phone, new_phone)
        return f"Phone for '{name}' updated."
    except ValueError as e:
        return str(e)

 
@input_error
def show_phone(args, book: AddressBook):
    if len(args) != 1:
        return "Usage: phone <name>"

    name = args[0]
    record = book.find(name)

    return ", ".join(str(phone) for phone in record.phones)


def main():
    # book = AddressBook()
    book = AddressBook.load_data()
    print("Welcome to the assistant bot!")
    while True:
        user_input = input("Enter a command: ")
        if not user_input:
            continue
        command, args = parse_input(user_input)

        if command == "add":
            print(add_contact(args, book))
        elif command == "change":
            print(change_contact(args, book))
        elif command == "phone":
            print(show_phone(args, book))

        elif command == "all":
            print(show_all_contacts(book))
        elif command == "add-birthday":
            print(add_birthday(args, book))

        elif command == "show-birthday":
            print(show_birthday(args, book))

        elif command == "birthdays":
            print(birthdays(args, book))

        elif command in ["close", "exit"]:
            print("Good bye!")
            break
        elif command == "hello":
            print("How can I help you?")
       
        else:
            print("Invalid command.")
        AddressBook.save_data(book)


if __name__ == "__main__":
    main()