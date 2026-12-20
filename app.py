import sqlite3

DB_NAME = "hostel.db"


def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        with open("schema.sql", "r") as f:
            conn.executescript(f.read())

        # Insert sample hostel and room if empty
        if conn.execute("SELECT COUNT(*) FROM hostels").fetchone()[0] == 0:
            conn.execute(
                "INSERT INTO hostels (name, type) VALUES (?, ?)",
                ("Block A", "Boys")
            )

            conn.execute(
                "INSERT INTO rooms (hostel_id, room_number, capacity) VALUES (?, ?, ?)",
                (1, "101", 2)
            )


def display_table(headers, rows):
    if not rows:
        print("\nNo records found.")
        return

    rows = [[str(value) for value in row] for row in rows]

    widths = [
        max(len(str(headers[i])), max(len(row[i]) for row in rows))
        for i in range(len(headers))
    ]

    line = "+".join("-" * (w + 2) for w in widths)

    print("\n+" + line + "+")

    print("| " + " | ".join(
        headers[i].ljust(widths[i]) for i in range(len(headers))
    ) + " |")

    print("+" + line + "+")

    for row in rows:
        print("| " + " | ".join(
            row[i].ljust(widths[i]) for i in range(len(headers))
        ) + " |")

    print("+" + line + "+")


# ADD STUDENT
def add_student(enrollment_no, name, branch, phone):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            """INSERT INTO students
            (enrollment_no, name, branch, phone)
            VALUES (?, ?, ?, ?)""",
            (enrollment_no, name, branch, phone)
        )

    print(f"\nStudent added successfully: {name}")
    list_students()


# LIST STUDENTS
def list_students():
    with sqlite3.connect(DB_NAME) as conn:
        rows = conn.execute("""
            SELECT student_id, enrollment_no, name, branch, phone
            FROM students
            ORDER BY enrollment_no ASC
        """).fetchall()

    print("\n========== STUDENT RECORDS ==========")

    display_table(
        ["ID", "Enrollment No", "Name", "Branch", "Phone"],
        rows
    )


# EDIT STUDENT DETAILS
def edit_student():
    list_students()

    try:
        student_id = int(input("\nEnter Student ID to edit: "))

        with sqlite3.connect(DB_NAME) as conn:

            student = conn.execute("""
                SELECT enrollment_no, name, branch, phone
                FROM students
                WHERE student_id = ?
            """, (student_id,)).fetchone()

            if student is None:
                print("\nStudent ID not found!")
                return

            print("\n========== CURRENT STUDENT DETAILS ==========")
            display_table(
                ["Enrollment No", "Name", "Branch", "Phone"],
                [student]
            )

            print("\nEnter new details (Press Enter to keep old details)")

            enrollment_no = input(
                f"Enrollment No [{student[0]}]: "
            ).strip() or student[0]

            name = input(
                f"Name [{student[1]}]: "
            ).strip() or student[1]

            branch = input(
                f"Branch [{student[2]}]: "
            ).strip() or student[2]

            phone = input(
                f"Phone [{student[3]}]: "
            ).strip() or student[3]

            conn.execute("""
                UPDATE students
                SET enrollment_no = ?,
                    name = ?,
                    branch = ?,
                    phone = ?
                WHERE student_id = ?
            """, (enrollment_no, name, branch, phone, student_id))

        print("\nStudent details updated successfully!")

        # Display updated sorted student table
        list_students()

    except ValueError:
        print("\nInvalid Student ID! Please enter a number.")

    except sqlite3.IntegrityError:
        print("\nError: Enrollment number already exists or data violates a database constraint.")


# ALLOT ROOM
def allot_room(student_id, room_id):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            """INSERT INTO allotments
            (student_id, room_id, status)
            VALUES (?, ?, 'Active')""",
            (student_id, room_id)
        )

    print("\nRoom allotted successfully!")
    view_allotments()


# VIEW ALLOTMENTS
def view_allotments():
    with sqlite3.connect(DB_NAME) as conn:
        query = """
            SELECT
                s.student_id,
                s.name,
                h.name,
                r.room_number,
                a.status
            FROM allotments a
            JOIN students s ON a.student_id = s.student_id
            JOIN rooms r ON a.room_id = r.room_id
            JOIN hostels h ON r.hostel_id = h.hostel_id
            WHERE a.status = 'Active'
            ORDER BY h.name ASC, r.room_number ASC, s.name ASC
        """

        rows = conn.execute(query).fetchall()

    print("\n========== ROOM ALLOTMENT RECORDS ==========")

    display_table(
        ["Student ID", "Student Name", "Hostel", "Room No", "Status"],
        rows
    )


# MAIN MENU
if __name__ == "__main__":

    init_db()

    while True:

        print("\n========== HOSTEL MANAGEMENT SYSTEM ==========")
        print("1. Add Student")
        print("2. List Students")
        print("3. Edit Student Details")
        print("4. Allot Room")
        print("5. View Allotments")
        print("6. Exit")

        choice = input("\nChoose an option: ").strip()

        if choice == "1":

            enrollment_no = input("Enrollment No: ")
            name = input("Name: ")
            branch = input("Branch: ")
            phone = input("Phone: ")

            add_student(enrollment_no, name, branch, phone)

        elif choice == "2":

            list_students()

        elif choice == "3":

            edit_student()

        elif choice == "4":

            try:
                student_id = int(input("Student ID: "))
                room_id = int(input("Room ID: "))

                allot_room(student_id, room_id)

            except ValueError:
                print("Please enter valid numeric IDs.")

        elif choice == "5":

            view_allotments()

        elif choice == "6":

            print("\nThank you for using Hostel Management System!")
            break

        else:

            print("\nInvalid choice! Please try again.")