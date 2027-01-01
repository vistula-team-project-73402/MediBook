**MediBook – System Architecture**



**1. Overview**



MediBook is a web-based medical appointment management application. It allows users to view doctors, manage doctor information, book appointments, and cancel appointments.



**2. Architecture**



The application uses a simple three-layer architecture:



1\. \*\*Frontend:\*\* HTML, CSS and JavaScript provide the user interface.

2\. \*\*Backend:\*\* Python and FastAPI handle API requests and application logic.

3\. \*\*Database:\*\* SQLite stores doctors and appointment information. SQLAlchemy manages database operations.



**3. System Components**



**Frontend**

\- `index.html` – application structure.

\- `style.css` – visual styling and responsive layout.

\- `script.js` – user interactions and API communication.



**Backend**

\- `main.py` – FastAPI application and REST API endpoints.

\- `models.py` – database models.

\- `database.py` – database connection and session configuration.



**Database**

\- `medibook.db` – SQLite database file.



**4. Data Flow**



1\. A user interacts with the MediBook frontend.

2\. JavaScript sends an HTTP request to the FastAPI backend.

3\. FastAPI processes the request.

4\. SQLAlchemy communicates with the SQLite database.

5\. The backend returns a response.

6\. JavaScript updates the interface.



**5. Main Functional Modules**



\- Dashboard and statistics

\- Doctor management

\- Appointment booking

\- Appointment cancellation

\- Appointment listing



**6. API Communication**



The frontend communicates with the backend through REST API endpoints using HTTP requests.



The API documentation is available at:



`http://127.0.0.1:8001/docs`



**7. Data Persistence**



SQLite provides persistent storage. Data remains stored in the database file between application restarts.

