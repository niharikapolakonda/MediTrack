// MediTrack JavaScript

document.addEventListener("DOMContentLoaded", function () {

    // 1. Welcome message
    console.log("Welcome to MediTrack Healthcare!");

    // 2. Confirm before logout
    const logoutLinks = document.querySelectorAll('a[href="/logout"]');

    logoutLinks.forEach(function (link) {
        link.addEventListener("click", function (event) {
            const confirmLogout = confirm(
                "Are you sure you want to logout?"
            );

            if (!confirmLogout) {
                event.preventDefault();
            }
        });
    });

    // 3. Appointment booking validation
    const bookingForm = document.querySelector("#bookingForm");

    if (bookingForm) {
        bookingForm.addEventListener("submit", function (event) {

            const dateInput = document.querySelector("#date");
            const timeInput = document.querySelector("#time");

            if (!dateInput.value || !timeInput.value) {
                event.preventDefault();
                alert("Please select appointment date and time.");
                return;
            }

            const selectedDate = new Date(
                dateInput.value + "T00:00:00"
            );

            const today = new Date();
            today.setHours(0, 0, 0, 0);

            if (selectedDate < today) {
                event.preventDefault();
                alert("Please select a future date.");
                return;
            }

            alert("Submitting your appointment request!");
        });
    }

    // 4. Search doctors
    const searchInput = document.querySelector("#doctorSearch");
    const doctorCards = document.querySelectorAll(".doctor-card");

    if (searchInput) {
        searchInput.addEventListener("input", function () {

            const searchValue = searchInput.value.toLowerCase();

            doctorCards.forEach(function (card) {
                const doctorName = card.textContent.toLowerCase();

                card.style.display =
                    doctorName.includes(searchValue) ? "" : "none";
            });

        });
    }

});