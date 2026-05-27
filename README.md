# Smart Parking Management System

Flask + MySQL smart parking app for Hubli and Dharwad.

## Features

- User registration and login with normal/plain demo passwords
- Admin login: `admin` / `admin123`
- MySQL database connection for phpMyAdmin/XAMPP
- Seeded parking places across Hubli and Dharwad, including INOX Cinemas Parking
- Vehicle-number-only booking validation, for example `KA 25 AB 1234`
- User dashboard with total, booked, and available slots using color coding
- Visible slot grid so users can select an exact slot before booking
- Booking receipts with slot number and print option
- Admin dashboard with all registered users, edit/delete users, all bookings, and user operation history

## Database

Import `database.sql` in phpMyAdmin, or let Flask create the tables automatically on first request.

Default MySQL connection in `app.py`:

```python
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=
MYSQL_DATABASE=smart_parking
```

If your MySQL root user has a password, set it before running:

```powershell
$env:MYSQL_PASSWORD="your_mysql_password"
```

## Run

```powershell
pip install -r requirements.txt
python app.py
```

Open:

```text
http://localhost:5000
```

## Project Structure

```text
Smart Parking/
  app.py
  database.sql
  requirements.txt
  templates/
    admin.html
    index.html
    login.html
    register.html
  static/
    script.js
    style.css
```
