
const API_URL = "http://127.0.0.1:8001";

const messageBox = document.getElementById("message");

function showMessage(message, type = "success") {
    messageBox.textContent = message;
    messageBox.className = "message " + type;
}

async function apiRequest(endpoint, options = {}) {
    const response = await fetch(API_URL + endpoint, {
        headers: {
            "Content-Type": "application/json"
        },
        ...options
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || "Something went wrong");
    }

    return data;
}

// Navigation
document.querySelectorAll(".nav-button").forEach(button => {
    button.addEventListener("click", () => {
        document.querySelectorAll(".nav-button").forEach(item => {
            item.classList.remove("active");
        });

        document.querySelectorAll(".page-section").forEach(section => {
            section.classList.add("hidden");
        });

        button.classList.add("active");

        const section = document.getElementById(button.dataset.section);
        section.classList.remove("hidden");

        if (button.dataset.section === "dashboard") {
            loadDashboard();
        }

        if (button.dataset.section === "doctors") {
            loadDoctors();
        }

        if (button.dataset.section === "appointments") {
            loadDoctors();
            loadAppointments();
        }
    });
});

// Dashboard
async function loadDashboard() {
    try {
        const stats = await apiRequest("/statistics");

        document.getElementById("totalDoctors").textContent =
            stats.total_doctors;

        document.getElementById("totalAppointments").textContent =
            stats.total_appointments;

        document.getElementById("bookedAppointments").textContent =
            stats.booked_appointments;

        document.getElementById("cancelledAppointments").textContent =
            stats.cancelled_appointments;

    } catch (error) {
        showMessage("Dashboard error: " + error.message, "error");
    }
}

document.getElementById("refreshDashboard").addEventListener("click", loadDashboard);

// Doctors
async function loadDoctors() {
    try {
        const doctors = await apiRequest("/doctors");

        const doctorList = document.getElementById("doctorList");
        const doctorSelect = document.getElementById("doctorSelect");

        doctorList.innerHTML = "";
        doctorSelect.innerHTML =
            '<option value="">Select a doctor</option>';

        if (doctors.length === 0) {
            doctorList.textContent = "No doctors available.";
            return;
        }

        const table = document.createElement("table");
        table.className = "table";

        table.innerHTML = `
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Name</th>
                    <th>Specialization</th>
                </tr>
            </thead>
            <tbody></tbody>
        `;

        const tbody = table.querySelector("tbody");

        doctors.forEach(doctor => {
            const row = document.createElement("tr");

            [doctor.id, doctor.name, doctor.specialization].forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value;
                row.appendChild(cell);
            });

            tbody.appendChild(row);

            const option = document.createElement("option");
            option.value = doctor.id;
            option.textContent =
                doctor.name + " - " + doctor.specialization;

            doctorSelect.appendChild(option);
        });

        doctorList.appendChild(table);

    } catch (error) {
        showMessage("Could not load doctors: " + error.message, "error");
    }
}

// Add doctor
document.getElementById("doctorForm").addEventListener("submit", async event => {
    event.preventDefault();

    const doctor = {
        name: document.getElementById("doctorName").value.trim(),
        specialization: document.getElementById("doctorSpecialization").value.trim()
    };

    try {
        await apiRequest("/doctors", {
            method: "POST",
            body: JSON.stringify(doctor)
        });

        event.target.reset();

        showMessage("Doctor added successfully.");
        loadDoctors();
        loadDashboard();

    } catch (error) {
        showMessage(error.message, "error");
    }
});

// Appointments
async function loadAppointments() {
    try {
        const appointments = await apiRequest("/appointments");
        const appointmentList = document.getElementById("appointmentList");

        appointmentList.innerHTML = "";

        if (appointments.length === 0) {
            appointmentList.textContent = "No appointments found.";
            return;
        }

        const table = document.createElement("table");
        table.className = "table";

        table.innerHTML = `
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Patient</th>
                    <th>Doctor ID</th>
                    <th>Date</th>
                    <th>Time</th>
                    <th>Status</th>
                    <th>Action</th>
                </tr>
            </thead>
            <tbody></tbody>
        `;

        const tbody = table.querySelector("tbody");

        appointments.forEach(appointment => {
            const row = document.createElement("tr");

            const values = [
                appointment.id,
                appointment.patient_name,
                appointment.doctor_id,
                appointment.appointment_date,
                appointment.appointment_time,
                appointment.status
            ];

            values.forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value;
                row.appendChild(cell);
            });

            const actionCell = document.createElement("td");

            if (appointment.status === "Booked") {
                const cancelButton = document.createElement("button");

                cancelButton.textContent = "Cancel";
                cancelButton.className = "action-button";

                cancelButton.addEventListener("click", () => {
                    cancelAppointment(appointment.id);
                });

                actionCell.appendChild(cancelButton);
            } else {
                actionCell.textContent = "-";
            }

            row.appendChild(actionCell);
            tbody.appendChild(row);
        });

        appointmentList.appendChild(table);

    } catch (error) {
        showMessage("Could not load appointments: " + error.message, "error");
    }
}

// Book appointment
document.getElementById("appointmentForm").addEventListener("submit", async event => {
    event.preventDefault();

    const appointment = {
        patient_name: document.getElementById("patientName").value.trim(),
        doctor_id: Number(document.getElementById("doctorSelect").value),
        appointment_date: document.getElementById("appointmentDate").value,
        appointment_time: document.getElementById("appointmentTime").value
    };

    try {
        await apiRequest("/appointments", {
            method: "POST",
            body: JSON.stringify(appointment)
        });

        event.target.reset();

        showMessage("Appointment booked successfully.");
        loadAppointments();
        loadDashboard();

    } catch (error) {
        showMessage(error.message, "error");
    }
});

// Cancel appointment
async function cancelAppointment(id) {
    if (!confirm("Are you sure you want to cancel this appointment?")) {
        return;
    }

    try {
        await apiRequest("/appointments/" + id, {
            method: "DELETE"
        });

        showMessage("Appointment cancelled successfully.");
        loadAppointments();
        loadDashboard();

    } catch (error) {
        showMessage(error.message, "error");
    }
}

// Initial loading
loadDashboard();
loadDoctors();
