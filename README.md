# TaskFlow – Smart Task Management Application

TaskFlow is a productivity application designed to help users create, organize and track their personal tasks through a simple and responsive dashboard.

## Features

- User registration and login
- Secure, authenticated dashboard
- Create, edit and delete tasks
- Manage task priorities: Low, Medium and High
- Track task status: Pending, In Progress and Completed
- Set deadlines and descriptions
- Persistent task storage
- User-specific task access
- Responsive white-theme interface

## Technology Stack

- Frontend: HTML, CSS, JavaScript
- Backend: Python Flask
- Database: SQLite
- Authentication: Password hashing and server-side sessions

## Project Structure

```text
TaskFlow/
├── frontend/
├── backend/
├── database/
├── README.md
└── requirements.txt
```

*Note: Adjust the folder structure above to match the actual project.*

## Getting Started

1. Clone the repository:
   ```bash
   git clone YOUR_REPOSITORY_URL
   ```

2. Navigate into the project directory:
   ```bash
   cd TaskFlow
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure the required environment variables, including a secure Flask secret key.

5. Start the application using the project's configured Flask entry point.

6. Open the local application URL in your browser.

## Security

- Passwords are stored using secure hashing.
- Authenticated sessions protect dashboard access.
- Users can access only their own tasks.
- Secret configuration values should be stored in environment variables.

## Purpose

TaskFlow demonstrates full-stack application development, REST API integration, database persistence and secure user authentication.

---
