import streamlit as st
import cv2
import numpy as np
import face_recognition
import os
import pandas as pd
from datetime import datetime

# --- Project Setup ---
# Created by: Junna Abhishek & Team
# Project: AJ Smart Attendance

IMAGE_DIR = "student_faces"
LOG_FILE = "attendance_data.csv"

# Make sure the image folder exists so the code doesn't crash
if not os.path.exists(IMAGE_DIR):
    os.makedirs(IMAGE_DIR)

# Page Setup
st.set_page_config(page_title="AJ Smart Attendance", layout="wide")
st.title("AJ Smart Attendance System")
st.write("---")

# 1. Loading the student database
def get_known_faces():
    encodings = []
    names = []
    
    # Loop through the images in our folder
    for file in os.listdir(IMAGE_DIR):
        if file.endswith(".jpg") or file.endswith(".png"):
            # Load the photo and get the face encoding
            img = face_recognition.load_image_file(f"{IMAGE_DIR}/{file}")
            face_enc = face_recognition.face_encodings(img)
            
            if len(face_enc) > 0:
                encodings.append(face_enc[0])
                names.append(os.path.splitext(file)[0]) # Remove the .jpg extension
    return encodings, names

# 2. Marking attendance in CSV
def record_attendance(student_name):
    # If file doesn't exist, create it with headers
    if not os.path.exists(LOG_FILE):
        df = pd.DataFrame(columns=['Student Name', 'Date', 'Time'])
        df.to_csv(LOG_FILE, index=False)
    
    # Read current data
    df = pd.read_csv(LOG_FILE)
    today_date = datetime.now().strftime('%d-%m-%Y')
    now_time = datetime.now().strftime('%I:%M %p')
    
    # Logic: Only add if student hasn't been marked today
    check = df[(df['Student Name'] == student_name) & (df['Date'] == today_date)]
    
    if check.empty:
        new_row = {'Student Name': student_name, 'Date': today_date, 'Time': now_time}
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        df.to_csv(LOG_FILE, index=False)
        return True
    return False

# --- UI Menu ---
option = st.sidebar.selectbox("Choose Action", ["Home", "Attendance Scanner", "New Registration", "Records"])

if option == "Home":
    st.info("Welcome to the AJ Smart Attendance Project.")
    st.write("This system uses OpenCV and FaceID to track attendance.")

elif option == "New Registration":
    st.subheader("Add New Student")
    name_input = st.text_input("Enter Student Name")
    photo = st.camera_input("Capture Face")
    
    if st.button("Save to Database"):
        if name_input and photo:
            path = os.path.join(IMAGE_DIR, f"{name_input}.jpg")
            with open(path, "wb") as f:
                f.write(photo.getbuffer())
            st.success(f"Success! {name_input} is now registered.")
        else:
            st.warning("Please fill name and take photo.")

elif option == "Attendance Scanner":
    st.subheader("Live Attendance Mode")
    start = st.checkbox('Open Camera')
    screen = st.image([])
    
    known_encs, known_names = get_known_faces()
    
    if not known_encs:
        st.error("Error: Database is empty. Register students first.")
    elif start:
        cap = cv2.VideoCapture(0)
        while start:
            ret, frame = cap.read()
            if not ret: break
            
            # Reduce size for speed (Standard trick)
            small = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            rgb_small = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
            
            locs = face_recognition.face_locations(rgb_small)
            encs = face_recognition.face_encodings(rgb_small, locs)

            for (y1, x2, y2, x1), enc in zip(locs, encs):
                match = face_recognition.compare_faces(known_encs, enc)
                dist = face_recognition.face_distance(known_encs, enc)
                idx = np.argmin(dist)
                
                name = "Unknown"
                if match[idx]:
                    name = known_names[idx]
                    if record_attendance(name):
                        st.toast(f"Attendance Mark: {name}")

                # Draw rectangles (Scaling back up)
                y1, x2, y2, x1 = y1*4, x2*4, y2*4, x1*4
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(frame, name, (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

            screen.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        cap.release()

elif option == "Records":
    st.subheader("Attendance History")
    if os.path.exists(LOG_FILE):
        data = pd.read_csv(LOG_FILE)
        st.table(data)
    else:
        st.write("No attendance recorded yet.")
