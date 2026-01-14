# Attendance Automation System

A QR code-based automated attendance management system for schools that records student attendance and sends real-time SMS notifications to parents.

## Project Overview

This project provides two implementations of an attendance tracking system:
- **main.py**: Advanced system with SQLite database and Twilio SMS notifications
- **code.py**: Simplified CSV-based system for basic QR code scanning

Supporting the main system is **student_manager.py**, a database management utility.

## Features

### Main System (main.py)
- ✅ Real-time QR code scanning using webcam
- ✅ SQLite database for persistent student and attendance records
- ✅ Automatic SMS notifications to parents via Twilio API
- ✅ Duplicate attendance prevention (one entry per student per day)
- ✅ Live visual feedback on the video feed
- ✅ Error handling and validation

### Simple System (code.py)
- ✅ Basic QR code scanning
- ✅ CSV file storage
- ✅ Quick setup with minimal dependencies

### Database Management (student_manager.py)
- ✅ Add new students
- ✅ View all student records
- ✅ Update student information
- ✅ Manage parent contact details

## Project Structure

```
attendance-automation/
├── main.py                 # Advanced QR scanner with SMS notifications
├── code.py                 # Simple CSV-based QR scanner
├── student_manager.py      # Database management utility
├── school_records.db       # SQLite database (auto-created)
├── stud_details.csv        # Student details file (for code.py)
├── attendance.csv          # Attendance records (for code.py)
└── README.md              # This file
```

## Requirements

### Dependencies
- Python 3.7+
- OpenCV (`cv2`)
- pyzbar (QR code decoder)
- sqlite3 (included with Python)
- twilio (for SMS notifications)

### Install Dependencies
```bash
pip install opencv-python pyzbar twilio
```

### Twilio Account
- Create a free account at [twilio.com](https://twilio.com)
- Get your Account SID, Auth Token, and Twilio phone number
- Update the credentials in `main.py` (lines 14-16)

## Database Schema

### student_details Table
| Column | Type | Description |
|--------|------|-------------|
| admin_id | TEXT (PRIMARY KEY) | Unique student identifier |
| name | TEXT | Student's full name |
| class | TEXT | Class/grade level |
| division | TEXT | Division/section |
| parent_phone_number | TEXT | Parent's phone number for SMS |

### attendance_records Table
| Column | Type | Description |
|--------|------|-------------|
| admin_id | TEXT | Student identifier (Foreign Key) |
| name | TEXT | Student's name |
| class | TEXT | Class/grade |
| timestamp | TEXT | Date and time of attendance (YYYY-MM-DD HH:MM:SS) |

## Usage

### 1. Setup Students Database (First Time Only)

Run the database setup and add students:

```bash
python student_manager.py
```

Then add students using the provided functions in the Python interpreter or script.

### 2. Run Advanced Attendance Scanner (main.py)

```bash
python main.py
```

**Operations:**
- QR codes are scanned in real-time from the webcam
- Green text: Attendance successfully recorded + SMS sent to parent
- Red text: Student already marked present today or invalid QR code
- Press **ESC** to stop the scanner

### 3. Run Simple CSV Scanner (code.py)

```bash
python code.py
```

Requires `stud_details.csv` with columns: `Admin ID`, `Name`, `Class`

Press **ESC** to stop the scanner.

## How It Works

### Main System (main.py) Flow

```
1. Start QR Code Scanner
   ↓
2. Capture webcam frame
   ↓
3. Decode QR code (contains Admin ID)
   ↓
4. Look up student in database
   ├─ Student found?
   │  ├─ Yes: Check if already marked today
   │  │  ├─ Not marked: Record attendance → Send SMS to parent
   │  │  └─ Already marked: Show "already marked" message
   │  └─ No: Show "Invalid QR Code" message
   └─ Display feedback on video feed
   ↓
5. Repeat until ESC pressed
```

### SMS Notification Format

```
"Hello! This is to inform you that your child, [Student Name], 
has been marked present at school today at [Time]."
```

## Configuration

### Update Twilio Credentials (main.py)

Edit lines 14-16 in `main.py`:

```python
account_sid = "YOUR_ACCOUNT_SID"
auth_token = "YOUR_AUTH_TOKEN"
twilio_phone_number = "+1XXXXXXXXXX"  # Your Twilio phone number
```

## API Reference

### main.py Functions

**`check_admin_number(admin_no)`**
- Looks up student by Admin ID
- Returns: tuple (admin_id, name, class, parent_phone_number) or None

**`write_attendance(admin_no, student_name, student_class, parent_phone_number)`**
- Records attendance for the day
- Returns: (name, phone_number, time) if successful, None if already marked

**`send_sms(to_number, body_text)`**
- Sends SMS via Twilio API
- Handles errors gracefully

**`run_qr_scanner()`**
- Main function that runs the attendance system
- Continuously captures and decodes QR codes

### student_manager.py Functions

**`create_table()`**
- Initializes the student_details database table
- Adds missing columns if needed

**`add_student(admin_id, name, student_class, division, parent_phone_number)`**
- Adds a new student to the database
- Prevents duplicate Admin IDs

**`view_all_students()`**
- Displays all student records
- Formatted output

**`update_student(admin_id, new_name, new_class, new_division, new_phone)`**
- Updates existing student details

## Error Handling

- **Webcam Error**: Displays "Error: Could not open webcam"
- **Frame Read Error**: Displays "Error: Could not read frame"
- **SMS Error**: Catches and displays Twilio API errors
- **Database Error**: Handles SQL errors gracefully
- **Invalid QR Code**: Shows "Invalid QR Code or ID" message

## Troubleshooting

### Webcam not detected
- Ensure your device has a working webcam
- Check if another application is using the webcam
- Try restarting the script

### SMS not sending
- Verify Twilio credentials are correct
- Check if phone number format is valid (include country code)
- Ensure Twilio account has credits

### Database errors
- Delete `school_records.db` to reset the database
- Run `student_manager.py` to recreate tables
- Re-add students to the database

### QR Code not scanning
- Ensure QR code is clearly visible to the webcam
- Check lighting conditions
- Try moving the QR code closer to the camera

## Security Considerations

⚠️ **Important**
- **DO NOT** commit `school_records.db` with real student data to version control
- **DO NOT** hardcode Twilio credentials in production; use environment variables
- Protect `.db` files from unauthorized access
- Ensure parent phone numbers are stored securely

## Future Enhancements

- [ ] Web interface for attendance dashboard
- [ ] Email notifications as alternative to SMS
- [ ] Batch SMS sending optimization
- [ ] Attendance reports and analytics
- [ ] Multi-camera support
- [ ] API for attendance queries
- [ ] Role-based access control
- [ ] QR code generation for students

## License

This project is provided as-is for educational and hackathon purposes.

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Verify all dependencies are installed
3. Review database schema and CSV format
4. Ensure Twilio credentials are valid

---

**Last Updated**: January 14, 2026
