import cv2
from pyzbar.pyzbar import decode
import sqlite3
from datetime import datetime
import time
from twilio.rest import Client

# --- DATABASE CONNECTION ---
conn = sqlite3.connect('school_records.db')
c = conn.cursor()

# --- TWILIO CONFIGURATION ---
# Your Account SID and Auth Token from twilio.com/console
# You will need to replace these placeholder values.
account_sid = "YOUR_ACCOUNT_SID"
auth_token = "YOUR_AUTH_TOKEN"
twilio_phone_number = "+1XXXXXXXXXX"  # Your Twilio phone number

# --- HELPER FUNCTIONS ---
def check_admin_number(admin_no):
    """Checks if an admin ID exists in the student_details table and returns student data."""
    c.execute("SELECT admin_id, name, class, parent_phone_number FROM student_details WHERE admin_id = ?", (admin_no,))
    return c.fetchone()  # Returns a tuple or None if not found

def write_attendance(admin_no, student_name, student_class, parent_phone_number):
    """
    Inserts a new attendance record into the single attendance_records table.
    Returns student name, phone number, and timestamp if successful, otherwise None.
    """
    now = datetime.now()
    timestamp = now.strftime("%Y-%m-%d %H:%M:%S")

    # Check for existing record for today
    c.execute("SELECT * FROM attendance_records WHERE admin_id = ? AND date(timestamp) = date('now')", (admin_no,))
    if c.fetchone() is not None:
        return None  # Attendance already marked for this student today

    # Create the single attendance_records table if it doesn't exist
    c.execute('''
        CREATE TABLE IF NOT EXISTS attendance_records (
            admin_id TEXT,
            name TEXT,
            class TEXT,
            timestamp TEXT,
            FOREIGN KEY (admin_id) REFERENCES student_details (admin_id)
        )
    ''')
    conn.commit()

    # Insert the attendance record
    c.execute("INSERT INTO attendance_records (admin_id, name, class, timestamp) VALUES (?, ?, ?, ?)",
              (admin_no, student_name, student_class, timestamp))
    conn.commit()

    # Return the necessary details for the SMS function
    return student_name, parent_phone_number, now.strftime("%H:%M:%S")

# --- SMS NOTIFICATION FUNCTION ---
def send_sms(to_number, body_text):
    """Sends an SMS notification using the Twilio API."""
    try:
        client = Client(account_sid, auth_token)
        message = client.messages.create(
            to=to_number,
            from_=twilio_phone_number,
            body=body_text
        )
        print(f"SMS sent successfully! SID: {message.sid}")
    except Exception as e:
        print(f"Error sending SMS: {e}")

# --- MAIN LOGIC ---
def run_qr_scanner():
    """Main function to run the QR code attendance scanner."""
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return
    
    last_scanned_id = None
    last_scanned_time = time.time()

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Could not read frame.")
            break

        decoded_objects = decode(frame)

        for obj in decoded_objects:
            data = obj.data.decode('utf-8')
            admin_data = check_admin_number(data)

            if admin_data:
                admin_no, student_name, student_class, parent_phone_number = admin_data

                # Call write_attendance and capture its return value
                result = write_attendance(admin_no, student_name, student_class, parent_phone_number)

                if result:
                    # Unpack the values and send SMS if attendance was marked
                    name_to_send, phone_to_send, timestamp_to_send = result
                    
                    text_display = f"Attendance marked for {name_to_send}"
                    cv2.putText(frame, text_display, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    print(text_display)
                    
                    # Prepare and send SMS notification
                    sms_body = f"Hello! This is to inform you that your child, {name_to_send}, has been marked present at school today at {timestamp_to_send}."
                    send_sms(phone_to_send, sms_body)

                else:
                    # Logic for already marked attendance (no duplicate messages)
                    if last_scanned_id != admin_no or (time.time() - last_scanned_time) > 3:
                        text_display = f"{student_name} is already marked present today."
                        cv2.putText(frame, text_display, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                        print(text_display)
                        last_scanned_id = admin_no
                        last_scanned_time = time.time()
            else:
                # Logic for invalid QR code
                text_display = "Invalid QR Code or ID."
                cv2.putText(frame, text_display, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        cv2.imshow("QR Code Scanner", frame)

        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()
    conn.close()

if __name__ == "__main__":
    run_qr_scanner()
