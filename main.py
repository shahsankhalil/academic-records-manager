import email
import json
from abc import ABC, abstractmethod
from pathlib import Path

database = "school_data.json"  #Main Database
data = {"students" : [], "teachers" : []}  #Copied database

if Path(database).exists():
    with open(database, 'r') as f:
        content = f.read()
        if content:
            data = json.loads(content)


def save():
    with open(database, "w") as f:
        json.dump(data, f, indent=4)



class Persons(ABC):

    @abstractmethod
    def get_roles(self):
        pass

    @abstractmethod
    def register(self):
        pass

    @abstractmethod
    def show_details(self):
        pass


    @staticmethod
    def validate_email(email):
        if "@" in email and "." in email:
            return True
        else:
            return False


class Student(Persons):

    def get_roles(self):
        pass

    def register(self):
        name = input("Tell your name : ")
        age = int(input("Tell your age : "))
        email = input("Tell your email : ")
        roll_no = input("Tell your roll number : ")

        if not Persons.validate_email(email):
            print("Invalid Email!")
            return

        for i in data['students']:
            if i ['roll_no'] == roll_no:
                print("Student Already exists!")
                return
        

        data['students'].append({
            "name" : name,
            "age" : age,
            "roll_no" : roll_no,
            "grades" : {}
        })      

        save()
        print(f"Student {name} registered!")

    def show_details(self):
        roll_no = input("Tell your Roll number : ")
        for s in data['students']:
            if s['roll_no'] == roll_no:
                grades = s['grades']
                avg = sum(grades.values()) / len(grades) if grades else 0

                print(f"\n Name : {s['name']}")
                print(f" Roll no : {s['roll_no']}")
                print(f" Grades : {grades}")
                print(f" Average : {avg:.1f}")
                return

    def add_grades(self):
        roll_no = input("Tell your roll number : ")
        subject = input("Tell your subject : ")
        Marks = float(input("Tell your Marks : "))

        for i in data['students']:
            if i['roll_no'] == roll_no:
                i['grades'] [subject] = Marks
                save()
                print("Grades added Successfully")
                return
            else:
                print("Student not Found!")


class Teacher(Persons):
    def get_roles(self):
            pass
    
    def register(self):
        name = input("Tell your name : ")
        age = int(input("Tell your age : "))
        email = input("Tell your email : ")
        subject = input("Tell your subject : ")
        emp_id = input("Tell your employee ID : ")

        if not Persons.validate_email(email):
            print("Invalid Email!")
            return

        for i in data['teachers']:
            if i ['emp_id'] == emp_id:
                print("Teacher Already exists!")
                return

        data['teachers'].append({
                    "name" : name,
                    "age" : age,
                    "emp_id" : emp_id,
                    "subject" : subject,
                }) 
        save()
        print(f"Teacher {name} registered!")

    def show_details(self):
        emp_id = input("Tell your Employee ID : ")

        for t in data['teachers']:
             if t['emp_id'] == emp_id:
                
                print(f"\n Name : {t['name']}")
                print(f" Subject : {t['subject']}")
                print(f" Employee ID : {t['emp_id']}")
                return
        print("Teacher Not Found!")

stud = Student()
tea = Teacher()

print("Press 1 to register a Student")
print("Press 2 to register a Teacher")
print("Press 3 to add Grades")
print("Press 4 to show Student detail")
print("Press 5 to show Teacher detail")

choice = int(input("Please tell your Choice : "))

if choice == 1:
    stud.register()

elif choice == 2:
    tea.register()

elif choice == 3:
    stud.add_grades()

elif choice == 4:
    stud.show_details()

elif choice == 5:
    tea.show_details()