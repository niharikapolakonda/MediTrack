import sqlite3

conn = sqlite3.connect("meditrack.db")

# Add new columns to existing doctors table
existing_columns = {
    row[1] for row in conn.execute(
        "PRAGMA table_info(doctors)"
    ).fetchall()
}

new_columns = {
    "qualification": "TEXT",
    "designation": "TEXT",
    "hospital": "TEXT",
    "location": "TEXT",
    "profile_photo": "TEXT",
    "availability": "TEXT",
    "consultation_fee": "REAL",
    "source_url": "TEXT"
}

for column, data_type in new_columns.items():
    if column not in existing_columns:
        conn.execute(
            f"ALTER TABLE doctors ADD COLUMN {column} {data_type}"
        )

conn.commit()
conn.close()
import sqlite3

conn = sqlite3.connect("meditrack.db")

doctors = [
    (
        "Dr P Vijay Anand Reddy",
        "Radiation Oncologist",
        "MBBS, MD (Radiotherapy), DNB (Radiotherapy)",
        32,
        "Apollo Hospitals",
        "Jubilee Hills, Hyderabad",
        "MON-SAT",
        "https://www.apollohospitals.com/region/hyderabad/doctors/"
    ),
    (
        "Dr Sudhir Kumar",
        "Neurologist",
        "MBBS, MD (Internal Medicine), DM (Neurology)",
        26,
        "Apollo Hospitals",
        "Jubilee Hills, Hyderabad",
        "MON-SAT",
        "https://www.apollohospitals.com/region/hyderabad/doctors/"
    ),
    (
        "Dr Vijay Dikshit",
        "Cardiothoracic and Vascular Surgeon",
        "MBBS, MS (Surgery), MCh (Thoracic Surgery)",
        44,
        "Apollo Hospitals",
        "Jubilee Hills, Hyderabad", 
        "MON-SAT",
        "https://www.apollohospitals.com/region/hyderabad/doctors/"
    ),
    (
        "Dr Pratap Chandra Rath",
        "Cardiologist",
        "MBBS, MD, DM (Cardiology), FICC, FACC",
        42,
        "Apollo Hospitals",
        "Jubilee Hills, Hyderabad",
        "MON-SAT",
        "https://www.apollohospitals.com/region/hyderabad/doctors/"
    )
]

for doctor in doctors:

    exists = conn.execute("""
        SELECT id FROM doctors
        WHERE name = ? AND hospital = ?
    """, (doctor[0], doctor[4])).fetchone()

    if not exists:
        conn.execute("""
            INSERT INTO doctors (
                name, specialization, qualification,
                experience, hospital, location,
                availability, source_url
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, doctor)

conn.commit()
conn.close()

print("Doctor database updated successfully!")