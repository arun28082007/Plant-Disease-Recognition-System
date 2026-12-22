# AgroVision AI — Plant Disease Recognition System (Project Guide & Explanation)

This document explains **everything** about the **AgroVision AI** project—what it does, its features, how the code works file by file, how to demonstrate it, and how to answer questions from your teacher.

---

## 1. Project Summary (How to Introduce It to Your Teacher)

> **"AgroVision AI is an AI-powered Plant Disease Recognition System built using Python and TensorFlow/Keras. It takes a photo of a plant leaf, identifies whether the leaf is healthy or diseased across 39 classes and 14 crop species, and shows the disease cause and recommended treatment. It works both as a responsive Web Application (Flask) and a Desktop GUI Application (CustomTkinter), and supports real-time switching between English and Hindi."**

### Key Highlights
- **AI/Deep Learning Engine:** Uses a pre-trained TensorFlow/Keras image classification model (`plant_disease_recog_model_pwp.keras`) that processes `160 × 160` RGB leaf images.
- **39 Recognition Classes across 14 Crops:** Detects healthy leaves, specific fungal/bacterial/viral/pest diseases, and even non-leaf background photos.
- **Dual Interfaces:**
  1. **Web App (`app.py`)** — Built with Flask, HTML, CSS, and JavaScript.
  2. **Desktop App (`desktop_app.py`)** — Built with `customtkinter` and `Pillow`.
- **Bilingual Support (English & हिन्दी):** Full translation of all UI text, crop names, disease names, causes, and cures (`i18n.py`).
- **Actionable Output:** Not only names the disease, but also displays a status badge (*Healthy*, *Disease Detected*, or *No Leaf Detected*), confidence percentage, biological **Cause**, and **Recommended Action / Cure**.

---

## 2. System Architecture & Data Flow

Both the Web App and the Desktop App share the exact same AI engine (`predictor.py`), label database (`plant_disease.json`), and translation module (`i18n.py`).

```mermaid
flowchart TD
    User["User (Selects Leaf Image)"] --> Web["Web Interface (Flask + HTML/JS)\napp.py & templates/home.html"]
    User --> Desktop["Desktop Interface (CustomTkinter)\ndesktop_app.py"]

    Web --> Predictor["AI Prediction Engine\npredictor.py (PlantDiseasePredictor)"]
    Desktop --> Predictor

    Predictor --> Preprocess["1. Image Preprocessing\nResize to 160x160 & Convert to Array"]
    Preprocess --> Model["2. TensorFlow/Keras Model\nmodels/plant_disease_recog_model_pwp.keras"]
    Model --> Labels["3. Label & Metadata Lookup\nplant_disease.json (39 classes)"]
    Labels --> Format["4. Localization & Formatting\ni18n.py (English / Hindi)"]

    Format --> Output["Diagnosis Result:\nStatus Badge · Crop · Confidence %\nCondition · Cause · Recommended Action"]
```

---

## 3. All Features Explained in Detail

### A. 39-Class Plant Disease & Non-Leaf Detection
The system classifies images into **39 classes** covering **14 crop species**, plus a special class (`Background_without_leaves`) when no leaf is present in the image.

| Crop Species | Supported Conditions (Classes) |
| :--- | :--- |
| **Apple** (सेब) | Apple Scab, Black Rot, Cedar Apple Rust, Healthy |
| **Blueberry** (ब्लूबेरी) | Healthy |
| **Cherry** (चेरी) | Powdery Mildew, Healthy |
| **Corn** (मक्का) | Cercospora Leaf Spot / Gray Leaf Spot, Common Rust, Northern Leaf Blight, Healthy |
| **Grape** (अंगूर) | Black Rot, Esca (Black Measles), Leaf Blight (Isariopsis Leaf Spot), Healthy |
| **Orange** (संतरा) | Huanglongbing (Citrus Greening) |
| **Peach** (आड़ू) | Bacterial Spot, Healthy |
| **Bell Pepper** (शिमला मिर्च) | Bacterial Spot, Healthy |
| **Potato** (आलू) | Early Blight, Late Blight, Healthy |
| **Raspberry** (रास्पबेरी) | Healthy |
| **Soybean** (सोयाबीन) | Healthy |
| **Squash** (स्क्वैश) | Powdery Mildew |
| **Strawberry** (स्ट्रॉबेरी) | Leaf Scorch, Healthy |
| **Tomato** (टमाटर) | Bacterial Spot, Early Blight, Late Blight, Leaf Mold, Septoria Leaf Spot, Two-Spotted Spider Mites, Target Spot, Yellow Leaf Curl Virus, Tomato Mosaic Virus, Healthy |
| **Non-Leaf** | `Background_without_leaves` (alerts user that no foliage was detected) |

---

### B. AI Inference Pipeline (`predictor.py`)
1. **Singleton-like Thread-Safe Model Loading (`PlantDiseasePredictor`):**
   - Loads `models/plant_disease_recog_model_pwp.keras` and `plant_disease.json`.
   - Uses a `threading.Lock()` so multiple requests (web) or background threads (desktop) never clash while loading or predicting.
2. **Image Preprocessing (`extract_features`):**
   - Loads the image resized to `160 × 160` pixels (`IMAGE_TARGET_SIZE = (160, 160)`).
   - Converts it to a numerical NumPy array (`tf.keras.utils.img_to_array`) and wraps it into a batch of size 1 (`np.array([feature])`) because neural networks expect batch inputs.
3. **Prediction & Confidence (`predict_raw`):**
   - Runs `self.model.predict(features, verbose=0)`.
   - Finds the index of the highest score with `np.argmax(scores)`.
   - Checks if the output scores represent valid probabilities (top score between `0.0` and `1.0`, sum between `0.98` and `1.02`) and calculates `confidence` rounded to 1 decimal place (e.g., `98.4%`).
4. **Diagnosis Formatting (`format_prediction`):**
   - Splits labels formatted as `Crop___Condition` (e.g., `Potato___Early_blight`) into clean crop and condition names.
   - Assigns a semantic status:
     - `"healthy"` (Green badge) when `"healthy"` is in the condition.
     - `"alert"` (Red badge) when a disease is detected.
     - `"neutral"` (Gray badge) for `Background_without_leaves`.

---

### C. Web Application Features (`app.py`, `templates/home.html`, `static/css/style.css`)
1. **Flask Routes:**
   - `GET /` — Renders the main page in the user's preferred language.
   - `POST /upload/` — Accepts the leaf image (`img`), saves it safely in `uploadimages/` with a unique UUID prefix (`temp_<uuid>_<secure_filename>`), runs AI prediction, and returns results.
   - `GET /uploadimages/<filename>` — Serves the uploaded leaf image so it displays inside the diagnosis card.
   - `GET / POST /lang/<lang_code>` — Switches language (`en` or `hi`) and stores it in a cookie (`phasal_lang`) for 1 year.
2. **Modern Frontend UX:**
   - **Drag-and-Drop & Click Upload:** Supports PNG and JPG files with validation.
   - **Safe File Snapshotting:** JavaScript reads the selected file into memory (`file.arrayBuffer()` -> `Blob`) immediately to prevent browser upload errors (`ERR_UPLOAD_FILE_CHANGED`) on mobile devices or cloud drives.
   - **Instant Preview:** Shows a thumbnail, filename, file size (B / KB / MB), and a **Remove** button before submitting.
   - **AJAX (`fetch`) Submission with Fallback:** Submits without reloading the page, shows a loading spinner (`Analyzing...`), and smoothly scrolls to the diagnosis card. Also supports standard HTML form submission if needed.
   - **Responsive Design:** Clean layout on desktops, tablets, and mobile screens (`@media` rules at `768px` and `540px`), plus `prefers-reduced-motion` accessibility support.

---

### D. Desktop GUI Features (`desktop_app.py`)
1. **Clean Two-Pane Layout:**
   - **Left Pane:** Leaf image upload box, preview with file name/size, **Change** / **Clear** buttons, and the **Analyze Leaf** button.
   - **Right Pane:** Scrollable diagnosis area showing instructions + supported crops initially, and the formatted diagnosis card after analysis.
2. **Non-Freezing Background Threading:**
   - **Background Model Loader:** Opens the app window right away while loading the heavy TensorFlow model in a daemon thread. A status pill in the header shows `Loading model...` → `Model ready` (or `Model unavailable` with a **Retry Model Load** button).
   - **Background Inference:** Runs prediction in a background thread with an animated indeterminate progress bar so the UI stays responsive.
3. **Light & Dark Mode Toggle:**
   - Switch between **Light** and **Dark** themes anytime using the segmented button in the top-right header (`PALETTE` defines coordinated colors for both modes).
4. **EXIF Orientation Correction:**
   - Uses Pillow's `ImageOps.exif_transpose()` so photos taken on smartphones always appear right-side up.
5. **Dynamic Window Scaling & Keyboard Shortcuts:**
   - Automatically resizes the preview image and re-wraps text when the window is resized.
   - Shortcuts: `Ctrl+O` (or `Cmd+O` on macOS) to browse an image, `Enter` to analyze.

---

### E. Full Bilingual Support — English & Hindi (`i18n.py`)
- Contains `UI_STRINGS` (every button, title, hint, status, and error message), `CROPS_LIST` (14 crop names), and `DISEASE_TRANSLATIONS_HI` (all 39 disease names, causes, and treatments in Hindi).
- **Live Switching Without Re-analyzing:**
  - On the **Web App**, the server returns both English and Hindi prediction objects (`prediction_bundle`) in a single response, and embeds `I18N_BUNDLE` in the page. Clicking `EN` or `हिन्दी` updates all text and even translates the displayed diagnosis instantly in the browser.
  - On the **Desktop App**, toggling `EN` / `हिन्दी` re-renders static labels and re-formats the stored prediction (`_last_raw_result`) immediately.

---

## 4. Project File Structure

| File / Folder | Role in the Project |
| :--- | :--- |
| `app.py` | Flask web server handling routes, image uploads, language cookies, and prediction responses. |
| `desktop_app.py` | `customtkinter` desktop application with Light/Dark mode, threaded model loading, and shortcuts. |
| `predictor.py` | Core TensorFlow/Keras module: loads the model, preprocesses images to `160×160`, predicts class & confidence, and formats results. |
| `i18n.py` | Internationalization dictionary for English (`en`) and Hindi (`hi`) UI strings, crop names, and all 39 disease descriptions. |
| `plant_disease.json` | JSON database of all 39 classes containing each class's `name`, `cause`, and `cure`. |
| `templates/home.html` | Jinja2 HTML template + JavaScript for drag-and-drop upload, preview, async `fetch`, and instant language switching. |
| `static/css/style.css` | Responsive styling, color variables, status badges, dropzone UI, and mobile breakpoints. |
| `static/images/logo.svg` | Vector plant-pot logo displayed in the web header and browser favicon. |
| `models/` | Folder where the pre-trained model file `plant_disease_recog_model_pwp.keras` is stored. |
| `uploadimages/` | Temporary storage directory where images uploaded through the web app are saved and served from. |
| `requirements.txt` | Lists Python dependencies: `Flask`, `tensorflow`, `numpy`, `Pillow`, `customtkinter`. |
| `README.md` | Setup instructions, model download link, and commands to run the web or desktop app. |

---

## 5. How to Run & Demo to Your Teacher

### Setup Checklist
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Ensure the downloaded model file is placed at:
   `models/plant_disease_recog_model_pwp.keras`

### Demo Step-by-Step
1. **Show the Web App:**
   - Run `python app.py` and open `http://127.0.0.1:5000`.
   - Point out the clean UI, supported crops list (14 species), and the `EN | हिन्दी` toggle.
   - Drag and drop (or select) a diseased leaf image, show the instant preview, and click **Analyze Leaf**.
   - Show the output: status pill (*Disease Detected* / *Healthy*), crop tag, confidence %, **Cause**, and **Recommended Action**.
   - Click **हिन्दी** to show that the entire page and the diagnosis translate immediately without refreshing.
   - Optionally upload a non-leaf photo to demonstrate the **No Leaf Detected** safety handling.
2. **Show the Desktop App:**
   - Run `python desktop_app.py`.
   - Point out the **Model ready** indicator in the header (loaded in a background thread).
   - Toggle **Dark** mode to show the theme support.
   - Press `Ctrl+O` to pick an image and `Enter` to analyze.

---

## 6. Common Teacher / Viva Questions & Answers

**Q1: Which machine learning framework and model format are used?**
> We use **TensorFlow / Keras**, and the trained Convolutional Neural Network (CNN) is saved in the modern `.keras` format (`plant_disease_recog_model_pwp.keras`).

**Q2: How is an uploaded image prepared before passing it to the neural network?**
> In `predictor.py`, `extract_features()` resizes the image to `160 × 160` pixels (`IMAGE_TARGET_SIZE`), converts it into a 3D RGB NumPy array (`160 × 160 × 3`), and wraps it in a batch dimension `(1, 160, 160, 3)` before calling `model.predict()`.

**Q3: How does the app know the cause and cure for a disease?**
> The neural network predicts one of 39 class indices (`0–38`). That index maps to the corresponding entry in `plant_disease.json` (for English) or `DISEASE_TRANSLATIONS_HI` in `i18n.py` (for Hindi), which stores the disease name, biological cause, and recommended treatment.

**Q4: What happens if someone uploads a picture of a car or a wall instead of a leaf?**
> The model includes a 39th class called `Background_without_leaves`. When detected, the app shows a neutral **"No Leaf Detected"** status and asks the user to upload a clear photo of a plant leaf.

**Q5: Why did you build both a Web App and a Desktop App, and do they duplicate the AI code?**
> The Web App (`app.py`) is great for accessibility across phones and browsers, while the Desktop App (`desktop_app.py`) works as a standalone native window with offline convenience, dark mode, and keyboard shortcuts. Neither duplicates the AI code—both import `PlantDiseasePredictor` and `format_prediction` from `predictor.py`.

**Q6: Why does the desktop app use `threading`?**
> Loading a TensorFlow model and running neural network inference takes a moment. Running them on background daemon threads (`threading.Thread`) keeps the GUI responsive and allows us to show a live loading status and progress bar without freezing the window.

**Q7: How does instant English/Hindi switching work in the web browser?**
> When the web page loads, Flask passes `i18n_bundle` (all UI strings and crop lists) to JavaScript. When an image is analyzed, `/upload/` returns `prediction_bundle` containing both `en` and `hi` versions of the result. Clicking `EN` or `हिन्दी` updates the DOM in JavaScript instantly and saves the preference in a cookie via `/lang/<lang_code>`.
