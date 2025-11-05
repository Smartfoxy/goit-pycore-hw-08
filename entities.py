from collections import UserDict
from typing import Dict, List
from datetime import date, datetime, timedelta


class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


class Name(Field):
    def __init__(self, value):
        if len(value) > 2:
            super().__init__(value)
        else:
            raise NameNotValidError("⚠️ No name or name is too short, need more than 2 symbols")
            

class Phone(Field):
    def __init__(self, value):
        if self.isValid(value):
           super().__init__(value)
        else:
            raise PhoneNotValidFormatError("⚠️ Phone has to be in 10-digit format")
    
    def edit(self, value):
        if self.isValid(value):
            self.value = value
        else:
            raise PhoneNotValidFormatError("⚠️ Phone has to be in 10-digit format")
        
    def isValid(self, value):
        return len(value) == 10 and value.isdigit()


class Birthday(Field):
    value: date
    def __init__(self, value):
        try:
            date_obj = datetime.strptime(value, "%d.%m.%Y").date()
            super().__init__(date_obj)
        except ValueError:
            raise BirthdayNotValidFormatError("Invalid date format. Use DD.MM.YYYY")
        
    def __str__(self):
        return self.value.strftime("%d.%m.%Y")


class Record:
    name: Name
    phones: List[Phone]
    birthday: Birthday
    
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None
       
    def add_phone(self, value: str):
            already_exist = self.find_phone(value)
            if not already_exist:
                phone = Phone(value)
                self.phones.append(phone)
            
    def remove_phone(self, value: str):
        phone = self.find_phone(value)
        if phone:
            self.phones.remove(phone)
        else:
            raise EntityNotFoundError("There is no such phone")
         
    def edit_phone(self, value: str, new_value: str):
        phone = self.find_phone(value)
        if phone:
            phone.edit(new_value)
        else:
            raise EntityNotFoundError("There is no such phone")

    def find_phone(self, value: str):
        phone = next((p for p in self.phones if p.value == value), None)
        return phone
    
    def add_birthday(self, value: str):
        if self.birthday is not None:
            raise ValueAlreadySetError("⚠️ Birthday is already set.") 
     
        birthday = Birthday(value)
        self.birthday = birthday
       
    def __str__(self):
        birthday_str = f", birthday: {self.birthday.value.strftime('%d.%m.%Y')}" if self.birthday and self.birthday.value else ""
        return f"Contact name: {self.name.value}, phones: {'; '.join(p.value for p in self.phones)}{birthday_str}"
    
    def __getstate__(self):
        state = self.__dict__.copy()
        if self.birthday:
            state["birthday"] = self.birthday.value.strftime("%d.%m.%Y")
        return state
    
    def __setstate__(self, state):
        bd = state.get("birthday")
        if isinstance(bd, str):
            state["birthday"] = Birthday(bd)
        self.__dict__.update(state)


class AddressBook(UserDict[str, Record]):
    def add_record(self, record: Record):
        self.data[record.name.value] = record

    def find(self, name: str) -> Record:
        return self.data.get(name)
    
    def delete(self, name: str):
        self.data.pop(name, None)

    def get_upcoming_birthdays(self):
        upcoming_birthdays = []
        today = datetime.today().date()

        for name, record in self.data.items():
            birthday: Birthday = getattr(record, "birthday", None)

            if not birthday or not birthday.value:
                continue

            next_birthday = birthday.value.replace(year = today.year)

            if next_birthday < today:
                next_birthday = next_birthday.replace(year = next_birthday.year + 1)

            days_to_next_birthday = (next_birthday - today).days

            if days_to_next_birthday in range(0, 7):
                if next_birthday.isoweekday() in (6, 7):
                    next_birthday += timedelta(days=8 - next_birthday.isoweekday())

                upcoming_birthdays.append({"name": name, "congratulation_date": next_birthday.strftime("%d.%m.%Y")})
                
        upcoming_birthdays.sort(key=lambda x: datetime.strptime(x["congratulation_date"], "%d.%m.%Y"))
                
        return upcoming_birthdays

    def __getstate__(self):
        return self.data

    def __setstate__(self, state):
        self.data = state  


class NameNotValidError(Exception):
    pass

class PhoneNotValidFormatError(Exception):
    pass

class BirthdayNotValidFormatError(Exception):
    pass

class NotAllArgumentsError(Exception):
    pass

class ValueAlreadySetError(Exception):
    pass

class EntityNotFoundError(Exception):
    pass


