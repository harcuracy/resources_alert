import csv

def load_students(csv_path="students.csv"):
    students = []

    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            students.append({
                "name": row["name"].strip(),
                "email": row["email"].strip(),
                "phone": row["phone"].strip(),
                "interests": [i.strip() for i in row["interests"].split(";")],
                "department": row["department"].strip()
            })

    return students
