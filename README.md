**MediBook – Medical Appointment Booking System**



**Project Overview**



MediBook is a web-based medical appointment booking system designed to make it easier for patients to manage appointments with doctors.



The application provides a dashboard, doctor management, appointment booking, appointment cancellation, and basic statistics.



**Technologies Used**



**Backend**

\- Python

\- FastAPI

\- SQLAlchemy

\- SQLite



**Frontend**

\- HTML

\- CSS

\- JavaScript



**Main Features**



\- Dashboard with appointment statistics.

\- View and manage doctors.

\- Add new doctors.

\- Edit doctor information.

\- Delete doctors.

\- Book medical appointments.

\- View appointment history.

\- Cancel appointments.

\- Prevent booking the same doctor and time slot twice.



**Project Structure**



```text

MediBook/

├── backend/

│   ├── main.py

│   ├── models.py

│   ├── database.py

│   ├── requirements.txt

│   └── medibook.db

├── frontend/

│   ├── index.html

│   ├── style.css

│   └── script.js

├── doc/

├── README.md

└── .gitignore

```



**Installation and Setup**



**1. Clone the repository**



```bash

git clone https://github.com/vistula-team-project-73402/MediBook.git

cd MediBook

```



**2. Create and activate a virtual environment**



```bash

python -m venv .venv

```



Windows:



```cmd

.venv\\Scripts\\activate

```



**3. Install backend dependencies**



```bash

cd backend

pip install -r requirements.txt

```



**4. Run the backend**



```bash

python -m uvicorn main:app --host 127.0.0.1 --port 8001

```



API documentation:



http://127.0.0.1:8001/docs



**5. Run the frontend**



Open another terminal:



```bash

cd frontend

python -m http.server 5500

```



Open the application:



http://127.0.0.1:5500



**API**



The backend provides REST API endpoints for:

\- Doctors

\- Appointments

\- Statistics



Interactive API documentation is available at `/docs`.



**Database**



MediBook uses SQLite for persistent data storage and SQLAlchemy as its ORM.



**Project Status**



The application has been tested locally. Further testing, documentation, and project improvements are ongoing.

