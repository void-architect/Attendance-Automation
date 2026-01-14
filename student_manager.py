import sqlite3

# Function to connect to the database
def connect_db():
    """Establishes a connection to the SQLite database."""
    return sqlite3.connect('school_records.db')

# Function to initialize the database table
def create_table():
    """Creates the student_details table and ensures all required columns exist."""
    conn = None
    try:
        conn = connect_db()
        c = conn.cursor()
        
        # Create the table if it doesn't exist with all required columns
        c.execute('''
            CREATE TABLE IF NOT EXISTS student_details (
                admin_id TEXT PRIMARY KEY,
                name TEXT,
                class TEXT,
                division TEXT,
                parent_phone_number TEXT
            )
        ''')
        conn.commit()
        
        # Check if the parent_phone_number column exists, and add it if it doesn't
        c.execute("PRAGMA table_info(student_details)")
        columns = [column[1] for column in c.fetchall()]
        if 'parent_phone_number' not in columns:
            c.execute("ALTER TABLE student_details ADD COLUMN parent_phone_number TEXT")
            conn.commit()
            print("Added 'parent_phone_number' column to the 'student_details' table.")

        print("Database table 'student_details' is ready.")
    except sqlite3.Error as e:
        print(f"Error during database setup: {e}")
    finally:
        if conn:
            conn.close()

# Function to add a new student
def add_student(admin_id, name, student_class, division, parent_phone_number):
    """Adds a new student record to the database."""
    conn = None
    try:
        conn = connect_db()
        c = conn.cursor()
        c.execute("INSERT INTO student_details (admin_id, name, class, division, parent_phone_number) VALUES (?, ?, ?, ?, ?)", 
                  (admin_id, name, student_class, division, parent_phone_number))
        conn.commit()
        print(f"Student {name} with ID {admin_id} added successfully.")
    except sqlite3.IntegrityError:
        print(f"Error: A student with Admin ID {admin_id} already exists.")
    except sqlite3.Error as e:
        print(f"Error adding student: {e}")
    finally:
        if conn:
            conn.close()

# Function to view all students
def view_all_students():
    """Retrieves and prints all student records from the database."""
    conn = None
    try:
        conn = connect_db()
        c = conn.cursor()
        c.execute("SELECT * FROM student_details")
        students = c.fetchall()
        
        if not students:
            print("No students found in the database.")
            return

        print("\n--- All Student Records ---")
        for student in students:
            # Safely access the phone number, handling cases where it might not exist
            phone = student[4] if len(student) > 4 else 'N/A'
            print(f"ID: {student[0]}, Name: {student[1]}, Class: {student[2]}, Division: {student[3]}, Phone: {phone}")
        print("---------------------------\n")

    except sqlite3.Error as e:
        print(f"Error viewing students: {e}")
    finally:
        if conn:
            conn.close()

# Function to update student details
def update_student(admin_id, new_name, new_class, new_division, new_phone):
    """Updates the details of an existing student."""
    conn = None
    try:
        conn = connect_db()
        c = conn.cursor()
        c.execute("UPDATE student_details SET name = ?, class = ?, division = ?, parent_phone_number = ? WHERE admin_id = ?",
                  (new_name, new_class, new_division, new_phone, admin_id))
        conn.commit()
        if c.rowcount > 0:
            print(f"Student with ID {admin_id} updated successfully.")
        else:
            print(f"Error: Student with ID {admin_id} not found.")
    except sqlite3.Error as e:
        print(f"Error updating student: {e}")
    finally:
        if conn:
            conn.close()

# Function to delete a student
def delete_student(admin_id):
    """Deletes a student record from the database."""
    conn = None
    try:
        conn = connect_db()
        c = conn.cursor()
        c.execute("DELETE FROM student_details WHERE admin_id = ?", (admin_id,))
        conn.commit()
        if c.rowcount > 0:
            print(f"Student with ID {admin_id} deleted successfully.")
        else:
            print(f"Error: Student with ID {admin_id} not found.")
    except sqlite3.Error as e:
        print(f"Error deleting student: {e}")
    finally:
        if conn:
            conn.close()

# Command-line interface
if __name__ == "__main__":
    create_table()

    while True:
        print("\n--- Student Database Manager ---")
        print("1. Add a new student")
        print("2. View all students")
        print("3. Update student details")
        print("4. Delete a student")
        print("5. Exit")
        
        choice = input("Enter your choice: ")
        
        if choice == '1':
            admin_id = input("Enter Admin ID: ")
            name = input("Enter Name: ")
            student_class = input("Enter Class: ")
            division = input("Enter Division: ")
            parent_phone_number = input("Enter Parent's Phone Number (e.g., +919876543210): ")
            add_student(admin_id, name, student_class, division, parent_phone_number)
        
        elif choice == '2':
            view_all_students()
            
        elif choice == '3':
            view_all_students() # Show students before asking for ID
            admin_id = input("Enter Admin ID of the student to update: ")
            new_name = input("Enter new Name: ")
            new_class = input("Enter new Class: ")
            new_division = input("Enter new Division: ")
            new_phone = input("Enter new Parent's Phone Number: ")
            update_student(admin_id, new_name, new_class, new_division, new_phone)
            
        elif choice == '4':
            view_all_students() # Show students before asking for ID
            admin_id = input("Enter Admin ID of the student to delete: ")
            delete_student(admin_id)
            
        elif choice == '5':
            break
            
        else:
            print("Invalid choice. Please try again.")
