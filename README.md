# AgroVision AI — Plant Disease Recognition System

An AI-powered plant leaf disease recognition application built with TensorFlow/Keras, available as both a **responsive web application** and a **modern minimal desktop GUI**, with full **English** and **Hindi (हिन्दी)** support.

---

## Features

- **39-Class Leaf Classification:** Identifies diseases across **14 crop species** (Apple, Blueberry, Cherry, Corn, Grape, Orange, Peach, Bell Pepper, Potato, Raspberry, Soybean, Squash, Strawberry, and Tomato), plus healthy leaves and non-leaf background detection.
- **Minimal Responsive Web UI:** Drag-and-drop or file-picker upload, instant image preview, formatted diagnosis cards (status, crop, cause, and recommended action), and smooth desktop-to-mobile responsiveness (`app.py`).
- **Modern Minimal Desktop GUI:** Clean two-pane desktop interface built with `customtkinter` and `Pillow`, featuring background model loading, Light/Dark theme toggle, and responsive image/text scaling (`desktop_app.py`).
- **Bilingual Support (EN / हिन्दी):** Switch between English and Hindi in real time across UI controls, crop lists, and disease causes/treatments (`i18n.py`).

---

## Installation

1. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Linux Desktop GUI requirement (if `tkinter` is not pre-installed)**
   - Ubuntu / Debian: `sudo apt install python3-tk`
   - Fedora: `sudo dnf install python3-tkinter`
   - Arch: `sudo pacman -S tk`

---

## Model Setup

Download the pre-trained Keras model and place it in the `models/` directory:

1. **Download the model** from [Google Drive]([https://drive.google.com/file/d/1Ond7UzrNOfdAXWedjlZr2sDXYU6MRBuj/view?usp=sharing])
2. **Create the `models` folder** in the project root (if it does not exist):
   ```bash
   mkdir models
   ```
3. **Move the downloaded `.keras` file into `models/`** as `plant_disease_recog_model_pwp.keras`:
   ```bash
   mv /path/to/plant_disease_recog_model_pwp.keras models/
   ```
   *(If your model file uses a different filename, update `DEFAULT_MODEL_PATH` in `predictor.py`.)*

---

## Usage

### 1. Web Application
```bash
python app.py
```
Open the local URL printed in your terminal (typically `http://127.0.0.1:5000`) in your browser.

### 2. Desktop GUI
```bash
python desktop_app.py
```
Shortcuts: `Ctrl+O` / `Cmd+O` to browse an image, `Enter` to analyze.

---

## Project Structure

- `app.py` — Flask web server (`/`, `/upload/`, `/lang/<lang_code>`, `/uploadimages/<filename>`)
- `desktop_app.py` — `customtkinter` desktop application
- `predictor.py` — Shared TensorFlow model loader, image preprocessing (`160x160`), and prediction formatter
- `i18n.py` — English and Hindi UI strings, crop names, and 39-class disease translations
- `plant_disease.json` — Label metadata (`name`, `cause`, `cure`)
- `templates/home.html` & `static/css/style.css` — Responsive minimal web frontend
- `requirements.txt` — Python dependencies

---

## Credits

Developed and model trained by **Arun Anand**.
