# AJ Smart Attendance (1st Year CSE Project)

This project was built for our college Project Expo. It's a simple Python application that marks attendance automatically by recognizing faces through a webcam.

## How it works:
We used the `face_recognition` library to detect face encodings. When a student stands in front of the camera, the system compares their face to our "student_images" folder. If there is a match, it saves their name and time into a CSV file.

## Features:
- Real-time scanning using OpenCV.
- A dashboard made with Streamlit.
- Prevents double attendance for the same day.
- Can register new students on the spot using the laptop camera.

## Built By (Team Members):
- **Junna Abhishek**
- Bashetty Durga
- Prasad
- Devisri
- Honey

## Requirements:
- Python 3
- OpenCV
- Face Recognition
- Streamlit
- Pandas

To run it: just type `streamlit run app.py` in your terminal.
