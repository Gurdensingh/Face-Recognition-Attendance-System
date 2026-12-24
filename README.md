# Face Recognition Attendance System

A Flask web application that records student attendance using a webcam. Faces are detected with Haar Cascade and recognised with OpenCV's LBPH algorithm, and records are stored in SQLite.

## Features

- **Student registration** with automatic capture of 30 face samples
- **Duplicate face check** to stop the same person registering twice
- **Automatic model training** after a student is added or deleted
- **Webcam attendance** with a 10-second recognition window
- **One entry per student per day**
- **Attendance records** with date and time
- **CSV export**
- **Student management**, including deletion of records and face samples

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask |
| Computer vision | OpenCV (Haar Cascade, LBPH), NumPy, Pillow |
| Database | SQLite |
| Frontend | HTML, CSS, Jinja2 |

## How It Works

1. **Register:** enter a name and roll number, then the webcam captures face samples.
2. **Train:** the LBPH model is trained on the captured images.
3. **Recognise:** the live face is compared with the trained model.
4. **Record:** on a match, attendance is saved with the date and time.

## Project Structure

```
├── app.py              # Flask routes and face capture
├── recognizer.py       # Recognition and attendance marking
├── trainer.py          # Model training
├── database.py         # Database setup
├── templates/          # HTML pages
├── static/style.css    # Styling
├── trainer/            # Trained model
└── requirements.txt
```

## Getting Started

### Prerequisites

- Python 3
- A webcam
- Windows (the camera code uses DirectShow)

### Installation

```bash
git clone https://github.com/Gurdensingh/Face-Recognition-Attendance-System.git
cd Face-Recognition-Attendance-System

python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt

if not exist dataset mkdir dataset
if not exist trainer mkdir trainer

python app.py
```

The commands above are for Command Prompt. The app opens at `http://127.0.0.1:5000`.

## Usage

1. Open **Add Student** and enter the name and roll number.
2. Look at the camera until 30 samples are captured.
3. Select **Mark Attendance** and face the camera.
4. View results under **Attendance**, or select **Export CSV**.

Register at least one student before marking attendance.

## Limitations

- Roll numbers are limited to 0–30.
- Accuracy depends on lighting, camera quality and face angle.
- There is no liveness detection, so a photo may be accepted as a real face.
- There is no login system; the app is intended for local use.

## Future Improvements

- Admin authentication
- Liveness detection
- Date-wise filtering and reports
- Cross-platform camera support

## Author

**Guru**: [@Gurdensingh](https://github.com/Gurdensingh)
