# Mergington High School Activities API

A super simple FastAPI application that allows students to view and sign up for extracurricular activities.

## Features

- View all available extracurricular activities
- Teachers can sign up and unregister students after logging in
- Visitors can view activity participants without logging in

## Teacher accounts

Teacher credentials are read from `src/teachers.json`. The checked-in file is
empty by default; add one entry per teacher using a unique random salt and a
PBKDF2-HMAC-SHA256 password hash (600,000 iterations). Do not store plaintext
passwords in the file.

Generate a salt and hash interactively with Python (the password is entered
without being displayed):

```python
import getpass
import hashlib
import secrets

salt = secrets.token_bytes(16)
password = getpass.getpass("Teacher password: ").encode("utf-8")
password_hash = hashlib.pbkdf2_hmac("sha256", password, salt, 600_000)
print("salt:", salt.hex())
print("password_hash:", password_hash.hex())
```

Add the resulting values to `src/teachers.json` in this format:

```json
{
  "teachers": [
    {
      "username": "teacher-name",
      "salt": "generated-salt-hex",
      "password_hash": "generated-password-hash-hex"
    }
  ]
}
```

Teacher sessions use an HttpOnly, SameSite cookie and expire after one hour.
The signup and unregister API endpoints reject unauthenticated requests.

## Getting Started

1. Install the dependencies:

   ```
   pip install fastapi uvicorn
   ```

2. Run the application:

   ```
   python app.py
   ```

3. Open your browser and go to:
   - API documentation: http://localhost:8000/docs
   - Alternative documentation: http://localhost:8000/redoc

## API Endpoints

| Method | Endpoint                                                          | Description                                                         |
| ------ | ----------------------------------------------------------------- | ------------------------------------------------------------------- |
| GET    | `/activities`                                                     | Get all activities with their details and current participant count |
| GET    | `/auth/session`                                                    | Check the current teacher login                                     |
| POST   | `/auth/login`                                                      | Log in with a teacher username and password                         |
| POST   | `/auth/logout`                                                     | Log out                                                             |
| POST   | `/activities/{activity_name}/signup?email=student@mergington.edu` | Register a student (teacher login required)                         |
| DELETE | `/activities/{activity_name}/unregister?email=student@mergington.edu` | Unregister a student (teacher login required)                   |

## Data Model

The application uses a simple data model with meaningful identifiers:

1. **Activities** - Uses activity name as identifier:

   - Description
   - Schedule
   - Maximum number of participants allowed
   - List of student emails who are signed up

2. **Students** - Uses email as identifier:
   - Name
   - Grade level

All data is stored in memory, which means data will be reset when the server restarts.
