import cv2
import os
import numpy as np
from PIL import Image

def train_model():
    dataset_path = "dataset"
    trainer_path = "trainer/trainer.yml"

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    face_detector = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    faces = []
    ids = []

    for image_name in os.listdir(dataset_path):
        image_path = os.path.join(dataset_path, image_name)

        gray_img = Image.open(image_path).convert("L")
        img_np = np.array(gray_img, "uint8")

        student_id = int(image_name.split(".")[1])

        detected_faces = face_detector.detectMultiScale(img_np)

        for (x, y, w, h) in detected_faces:
            faces.append(img_np[y:y+h, x:x+w])
            ids.append(student_id)

    recognizer.train(faces, np.array(ids))
    recognizer.save(trainer_path)

    return True
