# Watiq

#### Video Demo: [YOUR_YOUTUBE_URL_HERE]

#### Description:

Watiq is a web-based platform designed to digitize paper-based government procedures in Tunisia. The current bureaucratic system requires citizens to fill out multiple paper forms, wait in long queues, and make multiple trips to government offices. Watiq addresses these issues by providing a digital solution for submitting administrative requests online, tracking their status, and receiving notifications when they are ready.

## Problem Statement

In Tunisia, obtaining government documents such as birth certificates, residence certificates, criminal record extracts, and passport renewals involves:
- Filling out multiple paper forms by hand
- Waiting in long queues at government offices
- Making multiple trips to collect documents
- Lack of transparency in the processing status
- Difficulty for people with disabilities to access services

Watiq solves these problems by providing a unified digital platform accessible from any device.

## Technologies Used

| Technology | Purpose |
|-----------|---------|
| **Python** | Backend server logic |
| **Flask** | Web framework for routing, sessions, and templates |
| **SQLite** | Database for storing users and requests |
| **HTML5** | Page structure and semantic markup |
| **CSS3** | Styling, animations, responsive design |
| **JavaScript** | Client-side interactivity, form validation, AJAX requests |
| **Jinja2** | Template engine for dynamic HTML rendering |
| **Werkzeug** | Password hashing and security |

## Files

### Backend

| File | Description |
|------|-------------|
| `app.py` | Main Flask application. Contains all routes, database operations, authentication logic, and API endpoints. |
| `requirements.txt` | Python dependencies: Flask, flask-session, Werkzeug |
| `watiq.db` | SQLite database (auto-created on first run). Stores users and service requests. |

### Frontend Templates

| File | Description |
|------|-------------|
| `templates/base.html` | Base layout template with shared CSS, navigation, accessibility toolbar, modals, and JavaScript. All other templates extend this. |
| `templates/index.html` | Home page with hero section, statistics, how-it-works steps, service cards, testimonials, and CTA. Contains login/register modal, service request modal, and track request modal. |
| `templates/dashboard.html` | User dashboard showing personal statistics and a table of all submitted requests with their status. |
| `templates/track.html` | Public tracking page where anyone can view request details by tracking ID. |

### Static Assets

| File | Description |
|------|-------------|
| `static/images/logo.jpeg` | Watiq logo image |
| `static/images/logo2.jpeg` | Hero section image |

## Features

### User Authentication
- Registration with National ID (CIN), name, email, and password
- Secure password hashing using Werkzeug
- Session-based login/logout
- Form validation (CIN must be 8 digits, password minimum 8 characters)

### Service Request Submission
- 6 service types: Birth Certificate, Residence Certificate, Criminal Record Extract, National ID Renewal, Passport Application, Office Appointment
- Automatic generation of unique tracking IDs (WTQ-XXXXXX format)
- Requests saved to the database and linked to the user

### Request Tracking
- Users can track any request by its tracking ID
- Public tracking page (no login required)
- Status display: Pending, Processing, Completed

### User Dashboard
- Overview of total requests, pending, processing, and completed counts
- Table view of all requests with tracking ID, service type, phone, status, and submission date
- Color-coded status badges

### Accessibility Features
- **High Contrast Mode**: Toggle for users with visual impairments
- **Large Text Mode**: Increases font size by 20%
- **Sign Language Support**: Placeholder sections for sign language videos
- **Keyboard Navigation**: Full keyboard accessibility for all interactive elements
- **ARIA Labels**: Screen reader support throughout the interface
- **Skip Links**: Quick navigation to main content
- **Focus Indicators**: Visible focus rings for keyboard users

### Responsive Design
- Mobile-friendly layout with media queries
- Flexible grid systems for cards and statistics
- Adjusted spacing and font sizes for smaller screens

## How to Run

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python app.py
```

3. Open your browser and navigate to:
```
http://127.0.0.1:5000
```

4. The database (`watiq.db`) will be created automatically on first run with a sample user:
   - CIN: `12345678`
   - Password: `password123`

## Design Choices

### Why Flask?
Flask is lightweight and easy to understand for a CS50 final project. It provides enough functionality (routing, sessions, templates) without the complexity of larger frameworks.

### Why SQLite?
SQLite is serverless, requires no configuration, and is perfect for a single-user or small-scale application. It is also what CS50 teaches in the course.

### Why Session-Based Auth?
Session-based authentication is simpler to implement than JWT or OAuth for a course project. It demonstrates understanding of server-side state management.

### Accessibility First
Tunisia has citizens with diverse abilities. Watiq was designed with accessibility as a core feature, not an afterthought. The sign language placeholders acknowledge that full implementation would require actual video content.

## Future Improvements

- Integration with actual Tunisian government APIs
- Email/SMS notifications for status updates
- Multi-language support (Arabic, French, English)
- Digital signature verification
- Admin panel for government officials to manage requests
- Document upload and storage
- Real-time chat support
- Mobile app (iOS/Android)

## Credits

- Built by [YOUR NAME] as the final project for CS50's Introduction to Computer Science
- Flag icons from [flagcdn.com](https://flagcdn.com)
- Profile images from [randomuser.me](https://randomuser.me)
- Font: Poppins from Google Fonts
