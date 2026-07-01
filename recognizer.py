import cv2
import sqlite3
from datetime import datetime
import time


def mark_attendance():

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read("trainer/trainer.yml")

    face_detector = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    start_time = time.time()
    time_limit = 10

    message = "Not able to recognize"

    while True:

        ret, frame = cam.read()

        if not ret or frame is None:
            message = "Camera Error"
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face_detector.detectMultiScale(gray, 1.3, 5)

        remaining_time = int(time_limit - (time.time() - start_time))

        cv2.putText(
            frame,
            f"Time Left: {remaining_time}s",
            (30, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (255, 255, 0),
            2
        )

        if len(faces) == 0:
            cv2.putText(
                frame,
                "No Face Detected",
                (30, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 0, 255),
                2
            )

        for (x, y, w, h) in faces:

            student_id, confidence = recognizer.predict(gray[y:y+h, x:x+w])

            if confidence < 60:

                conn = sqlite3.connect("attendance.db", timeout=30)
                cursor = conn.cursor()

                cursor.execute(
                    "SELECT name, roll FROM students WHERE id=?",
                    (student_id,)
                )

                student = cursor.fetchone()

                if student:
                    name, roll = student

                    now = datetime.now()
                    date = now.strftime("%Y-%m-%d")
                    time_now = now.strftime("%H:%M:%S")

                    cursor.execute("""
                    SELECT * FROM attendance
                    WHERE student_id=? AND date=?
                    """, (student_id, date))

                    already_marked = cursor.fetchone()

                    if not already_marked:
                        cursor.execute("""
                        INSERT INTO attendance(student_id, name, roll, date, time)
                        VALUES (?, ?, ?, ?, ?)
                        """, (student_id, name, roll, date, time_now))

                        conn.commit()
                        message = f"Attendance Marked: {name}"
                        cv2.rectangle(
                            frame,
                            (x, y),
                            (x+w, y+h),
                            (0, 255, 0),
                             2
                        )

                        cv2.putText(
                            frame,
                            message,
                            (x, y-10),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.8,
                            (0, 255, 0),
                            2
                        )
                        

                        
                        


                        

                    else:
                        message = f"Already Marked: {name}"

                    conn.close()

                    cv2.rectangle(
                        frame,
                        (x, y),
                        (x+w, y+h),
                        (0, 255, 0),
                        2
                    )

                    cv2.putText(
                        frame,
                        message,
                        (x, y-10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (0, 255, 0),
                        2
                    )

                    cv2.imshow("Face Recognition Attendance", frame)
                    cv2.waitKey(1500)
                    cam.release()
                    cv2.destroyAllWindows()

                    return message

                conn.close()

            else:
                cv2.rectangle(
                    frame,
                    (x, y),
                    (x+w, y+h),
                    (0, 0, 255),
                    2
                )

                cv2.putText(
                    frame,
                    "No Match Found",
                    (x, y-10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 0, 255),
                    2
                )

        cv2.imshow("Face Recognition Attendance", frame)

        if time.time() - start_time > time_limit:
            message = "Not able to recognize"

            cv2.putText(
                frame,
                message,
                (80, 120),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.2,
                (0, 0, 255),
                3
            )

            cv2.imshow("Face Recognition Attendance", frame)
            cv2.waitKey(2000)
            break

        if cv2.waitKey(1) == 13:
            break

    cam.release()
    cv2.destroyAllWindows()

    return message