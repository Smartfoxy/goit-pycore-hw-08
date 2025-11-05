import pickle
import sys
from entities import AddressBook, BirthdayNotValidFormatError, EntityNotFoundError, NameNotValidError, NotAllArgumentsError, PhoneNotValidFormatError, Record, ValueAlreadySetError

from file_manager import FileManager

def main():
    book = load_data()
    print("Hi! I'm your assistant bot")
    try:
        while True:
            run_bot(book)
    except KeyboardInterrupt:
        print("\nGood bye!")
        save_data(book)
        sys.exit(0)
    

def run_bot(book: AddressBook):
    user_input = input("enter your command: ")
    hadle_input(user_input, book)


def hadle_input(input: str, book: AddressBook):
    command, *args = parse_input(input)

    match command:
        case "hello":
            print("How can I help you?")
        case "add":
            print(add_contact(args, book))
        case "change":
            print(change_contact(args, book))
        case "phone":
            print(show_phones(args, book))
        case "add-birthday":
            print(add_birthday(args, book))
        case "show-birthday":
            print(show_birthday(args, book))
        case "birthdays":
            print(upcoming_birthdays(book))   
        case "all":
            print(show_all(book))
        case "exit" | "close": 
            print("Good bye!")
            save_data(book)
            sys.exit()
        case _:
            print("Invalid command. Try again.")


def parse_input(user_input: str):
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()
    return cmd, *args


def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except (
            NameNotValidError, 
            PhoneNotValidFormatError,
            BirthdayNotValidFormatError,
            NotAllArgumentsError,
            ValueAlreadySetError,
            EntityNotFoundError
        ) as e:
            return e
        except ValueError as e:
            return f"Some value error. {e}"
        except IndexError as e:
            return f"Some index error. {e}"
        except KeyError as e:
            return f"Some key error. {e}"

    return inner


@input_error
def add_contact(args, book: AddressBook) -> str:
    if len(args) < 2:
        raise NotAllArgumentsError("Enter name and phone please.")
    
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
def change_contact(args, book: AddressBook) -> str:
    if len(args) < 3:
        raise NotAllArgumentsError("Enter name, old phone and new phone please.")
    
    name, old_phone, new_phone, *_ = args
    message = "Contact updated."
    record = book.find(name)
   
    if record is None:
        raise EntityNotFoundError(f"No {name} in your contacts.")
    else:
        record.edit_phone(old_phone, new_phone)

    return message


@input_error
def add_birthday(args, book: AddressBook) -> str:
    if len(args) < 2:
        raise NotAllArgumentsError("Enter name and birthday please.")
    
    name, birthday, *_ = args
        
    record = book.find(name)
    if record is None:
        raise EntityNotFoundError(f"No {name} in your contacts.")
    else:
        record.add_birthday(birthday)
        return "Contact updated."


@input_error
def show_phones(args, book: AddressBook) -> str:
    if len(args) < 1:
        raise NotAllArgumentsError("Enter name please.")
       
    name = args[0]
    if name not in book:
        raise EntityNotFoundError(f"No {name} in your contacts.")
    
    return f"{name}'s phones: {'; '.join(p.value for p in book[name].phones)}"


@input_error
def show_birthday(args, book: AddressBook) -> str:
    if len(args) < 1:
        raise NotAllArgumentsError("Enter name please.")
       
    name = args[0]
    if name not in book:
        raise EntityNotFoundError(f"No {name} in your contacts.")
    
    if book[name].birthday:
        return f"{name}'s birthday: {book[name].birthday}"
    else:
        return f"you don't have {name}'s birthday"


@input_error
def upcoming_birthdays(book: AddressBook) -> str:
    birthdays = book.get_upcoming_birthdays()

    return f"{', '.join(b["name"]+": "+b["congratulation_date"] for b in birthdays)}"


def show_all(book: AddressBook):
    if len(book) == 0:
        return "You don't have any contacts :("
    
    lines = []
    for name, record in book.items():
        lines.append(f"{name}: {record}")
    
    return "\n".join(lines)


def save_data(book, filename="addressbook.pkl"):
    fm = FileManager()
    fm.save(filename, book)
        

def load_data(filename="addressbook.pkl"):
    fm = FileManager()
    try:
        return fm.load(filename)
    except (FileNotFoundError, EOFError, pickle.UnpicklingError):
        return AddressBook()
    


if __name__ == "__main__":
    main()