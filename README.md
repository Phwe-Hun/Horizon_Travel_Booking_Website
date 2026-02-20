# Horizon Travel Booking Website

A full-stack web application for travel bookings, developed as part of coursework.  
This project allows users to register, search for flights, make bookings, and view booking history. Admin users can manage journeys, fares, and users.

---

## Features

### User Functionality

- Register and log in
- Search for available flights by date, destination, and class
- Book flights and view booking history
- Form validation and error handling

### Admin Functionality

- Manage users, bookings, and fares
- Update journey details
- Generate reports and monitor bookings

---

## Technologies Used

- **Backend:** Python, Flask
- **Frontend:** HTML, CSS
- **Database:** MySQL
- **Version Control:** Git

---

## Project Structure

Horizon_Travel_Booking_Website/<br>
├── app.py                  # Main Flask application<br>
├── db_config.py            # Database connection settings<br>
├── templates/              # HTML templates<br>
├── static/                 # CSS, images, assets<br>
├── horizon_travel.sql      # Database schema & sample data<br>
├── erd_diagram.png         # Database ERD diagram<br>
└── README.md               # Project overview<br>

---

## Setup & Running

1. **Import the database:**  
   Import `horizon_travel.sql` into your MySQL server.

2. **Activate virtual environment (optional but recommended):**

```bash
# Windows PowerShell
.\venv\Scripts\Activate.ps1

# Windows CMD
venv\Scripts\activate.bat

# Linux/macOS
source venv/bin/activate

pip install -r requirements.txt

python app.py
```

## Learning Outcomes / Skills Gained

- Full-stack web development with Python and Flask
- Database integration with MySQL
- HTML/CSS templating and static asset management
- Debugging, problem-solving, and project organization
- Understanding of web app flow: user/admin functionality, booking process, and data handling
