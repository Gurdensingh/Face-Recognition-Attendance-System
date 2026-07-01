from flask import Flask, render_template, request, redirect, send_file
import sqlite3
import cv2
import csv

from database import init_db
from trainer import train_model
from recognizer import mark_attendance

app = Flask(__name__)

init_db()


@app.route("/")
def index():
    return render_template("index.html")
    

@app.route("/add-student", methods=["GET", "POST"])
def add_student():

    if request.method == "POST":

        name = request.form["name"]
        roll = request.form["roll"]
        # Roll number validation

        if not roll.isdigit():
            return """
            <h2 style='color:red; text-align:center; margin-top:50px;'>
            Invalid Roll Number.<br><br>
            Roll number must be between 00 and 30.
            </h2>
            """

        roll_number = int(roll)

        if roll_number < 0 or roll_number > 30:
            return """
            <h2 style='color:red; text-align:center; margin-top:50px;'>
            Invalid Roll Number.<br><br>
            Roll number must be between 00 and 30.
            </h2>
            """

        conn = sqlite3.connect("attendance.db", timeout=30)
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO students(name, roll) VALUES (?, ?)",
                (name, roll)
            )

            student_id = cursor.lastrowid
            conn.commit()
            conn.close()

            duplicate_name = capture_faces(student_id)

            if duplicate_name:

    # Delete newly inserted student
                conn = sqlite3.connect("attendance.db", timeout=30)
                cursor = conn.cursor()

                cursor.execute(

                    "DELETE FROM students WHERE id=?",
                    (student_id,)
                )

                conn.commit()
                conn.close()

                return f"""
                <h2 style='
                    color:red;
                    text-align:center;
                    margin-top:80px;
                    font-family:Arial;
                '>

                Face already stored with name:<br><br>

                {duplicate_name}

                </h2>
                """

            train_model()

            return redirect("/students")

        except sqlite3.IntegrityError:
            conn.close()
            return "Roll number already exists. Please use a different roll number."

        except sqlite3.OperationalError:
            conn.close()
            return "Database is locked. Close DB Browser/Excel and restart Flask."

    return render_template("add_student.html")

def capture_faces(student_id):

    recognizer = cv2.face.LBPHFaceRecognizer_create()

    try:
        recognizer.read("trainer/trainer.yml")
        model_exists = True

    except:
        model_exists = False

    cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    if not cam.isOpened():
        print("Error: Could not open webcam")
        return None

    face_detector = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    count = 0

    while True:

        ret, frame = cam.read()

        if not ret or frame is None:
            print("Failed to capture image from webcam")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face_detector.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:

            # CHECK DUPLICATE FACE
            if model_exists:

                detected_id, confidence = recognizer.predict(
                    gray[y:y+h, x:x+w]
                )

                if confidence < 50:

                    conn = sqlite3.connect("attendance.db")
                    cursor = conn.cursor()

                    cursor.execute(
                        "SELECT name FROM students WHERE id=?",
                        (detected_id,)
                    )

                    existing_student = cursor.fetchone()

                    conn.close()

                    if existing_student:

                        existing_name = existing_student[0]

                        cv2.putText(
                            frame,
                            f"Face already exists: {existing_name}",
                            (x, y-10),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.7,
                            (0, 0, 255),
                            2
                        )

                        cv2.imshow("Capturing Face Dataset", frame)
                        cv2.waitKey(2500)

                        cam.release()
                        cv2.destroyAllWindows()

                        return existing_name

            count += 1

            cv2.imwrite(
                f"dataset/User.{student_id}.{count}.jpg",
                gray[y:y+h, x:x+w]
            )

            cv2.rectangle(
                frame,
                (x, y),
                (x+w, y+h),
                (255, 0, 0),
                2
            )

            cv2.putText(
                frame,
                f"Capturing {count}/30",
                (x, y-10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )

        cv2.imshow("Capturing Face Dataset", frame)

        if cv2.waitKey(1) == 13 or count >= 30:
            break

    cam.release()
    cv2.destroyAllWindows()

    return None


@app.route("/students")
def students():

    conn = sqlite3.connect("attendance.db", timeout=30)
    cursor = conn.cursor()

    cursor.execute("SELECT id, name, roll FROM students ORDER BY id DESC")
    records = cursor.fetchall()

    conn.close()

    return render_template("students.html", records=records)


@app.route("/mark-attendance")
def attendance_mark():

    result = mark_attendance()

    return redirect("/attendance")


@app.route("/attendance")
def attendance():

    conn = sqlite3.connect("attendance.db", timeout=30)
    cursor = conn.cursor()

    cursor.execute("SELECT name, roll, date, time FROM attendance ORDER BY id DESC")
    records = cursor.fetchall()

    conn.close()

    return render_template("attendance.html", records=records)


@app.route("/export")
def export_csv():

    conn = sqlite3.connect("attendance.db", timeout=30)
    cursor = conn.cursor()

    cursor.execute("SELECT name, roll, date, time FROM attendance")
    records = cursor.fetchall()

    conn.close()

    filename = "attendance_export.csv"

    with open(filename, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Name", "Roll Number", "Date", "Time"])
        writer.writerows(records)

    return send_file(filename, as_attachment=True)

@app.route("/delete-student/<int:student_id>")
def delete_student(student_id):

    conn = sqlite3.connect("attendance.db", timeout=30)
    cursor = conn.cursor()

    # Delete attendance records
    cursor.execute(
        "DELETE FROM attendance WHERE student_id=?",
        (student_id,)
    )

    # Delete student record
    cursor.execute(
        "DELETE FROM students WHERE id=?",
        (student_id,)
    )

    conn.commit()
    conn.close()

    # Delete face images from dataset folder
    import os

    dataset_path = "dataset"

    for file in os.listdir(dataset_path):

        if file.startswith(f"User.{student_id}."):

            os.remove(
                os.path.join(dataset_path, file)
            )

    # Retrain model after deleting student
    try:
        train_model()

    except:
        pass

    return redirect("/students")

if __name__ == "__main__":
    import webbrowser
    import threading

    def open_browser():
        webbrowser.open("http://127.0.0.1:5000")

    threading.Timer(2, open_browser).start()

    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)