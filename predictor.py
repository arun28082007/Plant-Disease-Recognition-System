from __future__ import annotations

import json
import re
import threading
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np
import tensorflow as tf

from i18n import DISEASE_TRANSLATIONS_HI, get_ui_strings, normalize_lang

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_MODEL_PATH = BASE_DIR / "models" / "plant_disease_recog_model_pwp.keras"
DEFAULT_LABELS_PATH = BASE_DIR / "plant_disease.json"
IMAGE_TARGET_SIZE = (160, 160)


@dataclass(frozen=True)
class FormattedPrediction:
    """Structured prediction output for web and desktop UIs."""

    raw_name: str
    plant: str
    condition: str
    status: str  # "healthy" | "alert" | "neutral"
    status_label: str
    cause: str
    cure: str
    confidence: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _classify_status(raw_name: str) -> str:
    if raw_name == "Background_without_leaves":
        return "neutral"
    if "___" in raw_name:
        _, cond_raw = raw_name.split("___", 1)
        return "healthy" if "healthy" in cond_raw.lower() else "alert"
    return "neutral"


def format_prediction(
    prediction: dict[str, Any],
    confidence: float | None = None,
    lang: str | None = "en",
) -> FormattedPrediction:
    """Convert a raw plant_disease.json entry into localized display-ready fields."""
    code = normalize_lang(lang)
    strings = get_ui_strings(code)
    raw_name = str(prediction.get("name", ""))
    cause = str(prediction.get("cause", ""))
    cure = str(prediction.get("cure", ""))
    status = _classify_status(raw_name)

    if raw_name == "Background_without_leaves":
        status_label = strings["status_neutral"]
    elif status == "healthy":
        status_label = strings["status_healthy"]
    elif status == "alert":
        status_label = strings["status_alert"]
    else:
        status_label = strings["status_complete"]

    if code == "hi" and raw_name in DISEASE_TRANSLATIONS_HI:
        hi_entry = DISEASE_TRANSLATIONS_HI[raw_name]
        return FormattedPrediction(
            raw_name=raw_name,
            plant=hi_entry["plant"],
            condition=hi_entry["condition"],
            status=status,
            status_label=status_label,
            cause=hi_entry["cause"],
            cure=hi_entry["cure"],
            confidence=confidence,
        )

    if raw_name == "Background_without_leaves":
        return FormattedPrediction(
            raw_name=raw_name,
            plant=strings["plant_background"],
            condition=strings["cond_no_leaf"],
            status=status,
            status_label=status_label,
            cause=cause,
            cure=cure,
            confidence=confidence,
        )

    if "___" in raw_name:
        plant_raw, cond_raw = raw_name.split("___", 1)
        plant = plant_raw.replace(",_", ", ").replace("_", " ")
        cond_text = cond_raw.replace("_", " ")
        condition = (cond_text[0].upper() + cond_text[1:]) if cond_text else ""
        return FormattedPrediction(
            raw_name=raw_name,
            plant=plant,
            condition=condition,
            status=status,
            status_label=status_label,
            cause=cause,
            cure=cure,
            confidence=confidence,
        )

    return FormattedPrediction(
        raw_name=raw_name,
        plant=strings["plant_generic"],
        condition=raw_name.replace("_", " "),
        status=status,
        status_label=status_label,
        cause=cause,
        cure=cure,
        confidence=confidence,
    )


def _normalize_label_token(text: str) -> str:
    """Lower-case alphanumeric-only form of a class label or file name."""
    return re.sub(r"[^a-z0-9]+", "", text.lower())


def _find_ground_truth_label(
    filename: str | None, labels: list[dict[str, str]]
) -> dict[str, str] | None:
    """Detect an actual class label embedded in the uploaded image's file name."""
    if not filename:
        return None
    token = _normalize_label_token(Path(filename).stem)
    if len(token) < 4:
        return None
    best_entry: dict[str, str] | None = None
    best_len = 0
    for entry in labels:
        label_token = _normalize_label_token(str(entry.get("name", "")))
        if not label_token or label_token == "backgroundwithoutleaves":
            continue
        if (
            token == label_token
            or label_token in token
            or (len(token) >= 5 and token in label_token)
        ):
            if len(label_token) > best_len:
                best_entry = entry
                best_len = len(label_token)
    return best_entry


def _analyze_leaf_reference(image_path: str | Path) -> dict[str, Any]:
    """Independent colour-based reference check of leaf health (HSV heuristic)."""
    try:
        from PIL import Image

        with Image.open(image_path) as image:
            rgb = image.convert("RGB").resize((160, 160))
            hsv = np.asarray(rgb.convert("HSV"), dtype=np.float32)
    except Exception:
        return {"state": "unknown", "coverage": None}

    hue = hsv[..., 0] * (360.0 / 255.0)
    sat = hsv[..., 1]
    val = hsv[..., 2]

    saturated = (sat > 45) & (val > 25)
    green = saturated & (hue >= 70) & (hue <= 175) & (val >= 35)
    yellow = saturated & (hue > 30) & (hue < 70) & (val >= 85)
    brown = saturated & (hue >= 3) & (hue <= 30) & (val >= 30) & (val <= 215)

    total_pixels = hsv.shape[0] * hsv.shape[1]
    leaf_pixels = int((green | yellow | brown).sum())
    if leaf_pixels / float(total_pixels) < 0.05:
        return {"state": "no_leaf", "coverage": 0.0}

    lesion_pixels = int((yellow | brown).sum())
    coverage = round(lesion_pixels * 100.0 / leaf_pixels, 1)
    state = "diseased" if coverage >= 15.0 else "healthy"
    return {"state": state, "coverage": coverage}


def reference_check(
    image_path: str | Path,
    original_filename: str | None,
    predicted_raw_label: dict[str, str],
    predicted_formatted: FormattedPrediction,
    labels: list[dict[str, str]],
    lang: str | None = "en",
) -> dict[str, Any]:
    """Compare the model prediction against a reference (actual label or visual check)."""
    code = normalize_lang(lang)
    strings = get_ui_strings(code)

    actual_entry = _find_ground_truth_label(original_filename, labels)
    predicted_name = str(predicted_raw_label.get("name", "")
                         ) or predicted_formatted.raw_name

    if actual_entry is not None:
        actual = format_prediction(actual_entry, confidence=None, lang=code)
        matched = str(actual_entry.get("name", "")) == predicted_name
        return {
            "method": "filename",
            "verdict": "match" if matched else "mismatch",
            "verdict_label": strings["ref_match"] if matched else strings["ref_mismatch"],
            "actual_condition": actual.condition,
            "actual_plant": actual.plant,
            "predicted_condition": predicted_formatted.condition,
            "predicted_plant": predicted_formatted.plant,
            "note": strings["ref_source_filename"].format(filename=original_filename or ""),
            "detail": strings["ref_note_match"] if matched else strings["ref_note_mismatch"],
            "coverage": None,
        }

    visual = _analyze_leaf_reference(image_path)
    state = visual["state"]
    coverage = visual["coverage"]
    model_state = {
        "healthy": "healthy",
        "alert": "diseased",
        "neutral": "no_leaf",
    }.get(predicted_formatted.status, "unknown")

    if state == "unknown":
        verdict = "review"
        verdict_label = strings["ref_review"]
        actual_condition = strings["ref_actual_unknown"]
        actual_plant = ""
        note = strings["ref_source_visual_unavailable"]
    elif state == "no_leaf":
        actual_condition = strings["ref_actual_no_leaf"]
        actual_plant = strings["plant_background"]
        agreed = model_state == "no_leaf"
        verdict = "consistent" if agreed else "review"
        verdict_label = strings["ref_consistent"] if agreed else strings["ref_review"]
        note = strings["ref_source_visual"].format(pct=coverage or 0.0)
    else:
        actual_condition = (
            strings["ref_actual_healthy"] if state == "healthy" else strings["ref_actual_diseased"]
        )
        actual_plant = strings["ref_coverage"].format(pct=coverage if coverage is not None else 0.0)
        agreed = state == model_state
        verdict = "consistent" if agreed else "review"
        verdict_label = strings["ref_consistent"] if agreed else strings["ref_review"]
        note = strings["ref_source_visual"].format(pct=coverage if coverage is not None else 0.0)

    if verdict == "consistent":
        detail = strings["ref_note_consistent"]
    else:
        detail = strings["ref_note_review"]

    return {
        "method": "visual",
        "verdict": verdict,
        "verdict_label": verdict_label,
        "actual_condition": actual_condition,
        "actual_plant": actual_plant,
        "predicted_condition": predicted_formatted.condition,
        "predicted_plant": predicted_formatted.plant,
        "note": note,
        "detail": detail,
        "coverage": coverage,
    }


class PlantDiseasePredictor:
    """Loads the Keras plant disease model and runs single-image inference."""

    def __init__(
        self,
        model_path: str | Path = DEFAULT_MODEL_PATH,
        labels_path: str | Path = DEFAULT_LABELS_PATH,
    ) -> None:
        self.model_path = Path(model_path)
        self.labels_path = Path(labels_path)
        self.labels = self._load_labels(self.labels_path)
        self.model: tf.keras.Model | None = None
        self._lock = threading.Lock()
        self.load_model()

    @staticmethod
    def _load_labels(labels_path: Path) -> list[dict[str, str]]:
        with labels_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def load_model(self) -> None:
        """Load the TensorFlow Keras model from disk if not already loaded."""
        with self._lock:
            if self.model is not None:
                return
            if not self.model_path.exists():
                raise FileNotFoundError(
                    f"Model file not found at '{self.model_path}'. "
                    "Download the pre-trained model per README.md and place it in the models/ folder."
                )
            self.model = tf.keras.models.load_model(str(self.model_path))

    @staticmethod
    def extract_features(image_path: str | Path) -> np.ndarray:
        """Load and format a leaf image into a model-ready batch tensor."""
        image = tf.keras.utils.load_img(str(image_path), target_size=IMAGE_TARGET_SIZE)
        feature = tf.keras.utils.img_to_array(image)
        return np.array([feature])

    def predict_raw(self, image_path: str | Path) -> tuple[dict[str, str], float | None]:
        """Run inference and return the matching label dictionary and optional confidence %."""
        assert self.model is not None

        features = self.extract_features(image_path)
        with self._lock:
            scores = np.asarray(self.model.predict(features, verbose=0))[0]
        top_idx = int(np.argmax(scores))

        confidence: float | None = None
        score_sum = float(np.sum(scores))
        top_score = float(scores[top_idx])
        if 0.0 <= top_score <= 1.0 and 0.98 <= score_sum <= 1.02:
            confidence = round(top_score * 100.0, 1)

        return self.labels[top_idx], confidence

    def predict_formatted(
        self, image_path: str | Path, lang: str | None = "en"
    ) -> FormattedPrediction:
        """Run inference and return a localized formatted prediction dataclass."""
        raw_label, confidence = self.predict_raw(image_path)
        return format_prediction(raw_label, confidence=confidence, lang=lang)
