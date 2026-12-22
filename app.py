from pathlib import Path
import uuid

from flask import (
    Flask,
    jsonify,
    make_response,
    redirect,
    render_template,
    request,
    send_from_directory,
)
from werkzeug.utils import secure_filename

from i18n import get_all_ui_bundle, get_crops, get_ui_strings, normalize_lang
from predictor import PlantDiseasePredictor, format_prediction, reference_check

app = Flask(__name__)

UPLOAD_DIR = Path(__file__).resolve().parent / "uploadimages"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
LANG_COOKIE = "phasal_lang"

predictor = PlantDiseasePredictor()
predictor.load_model()


def _resolve_lang() -> str:
    candidate = (
        request.form.get("lang")
        or request.args.get("lang")
        or request.cookies.get(LANG_COOKIE)
    )
    return normalize_lang(candidate)


def _render_page(lang: str, **extra):
    context = {
        "lang": lang,
        "t": get_ui_strings(lang),
        "crops": get_crops(lang),
        "i18n_bundle": get_all_ui_bundle(),
        "prediction_bundle": None,
        "error_message": None,
    }
    context.update(extra)
    return render_template("home.html", **context)


@app.route("/uploadimages/<path:filename>")
def uploaded_images(filename):
    return send_from_directory(str(UPLOAD_DIR), filename)


@app.route("/lang/<lang_code>", methods=["GET", "POST"])
def set_language(lang_code):
    lang = normalize_lang(lang_code)
    if request.is_json or request.headers.get("X-Requested-With") == "fetch":
        resp = make_response(jsonify({"lang": lang}))
    else:
        resp = make_response(redirect("/"))
    resp.set_cookie(LANG_COOKIE, lang, max_age=60 * 60 * 24 * 365, samesite="Lax")
    return resp


@app.route("/", methods=["GET"])
def home():
    lang = _resolve_lang()
    resp = make_response(_render_page(lang))
    if request.args.get("lang"):
        resp.set_cookie(LANG_COOKIE, lang, max_age=60 * 60 * 24 * 365, samesite="Lax")
    return resp


def model_predict(image):
    prediction_label, _ = predictor.predict_raw(image)
    return prediction_label


@app.route("/upload/", methods=["POST", "GET"])
def uploadimage():
    if request.method != "POST":
        return redirect("/")

    is_fetch = request.headers.get("X-Requested-With") == "fetch"
    lang = _resolve_lang()
    image = request.files.get("img")
    if image is None or not image.filename:
        msg = get_ui_strings(lang)["err_no_file"]
        if is_fetch:
            return jsonify({"ok": False, "error": msg}), 400
        return _render_page(lang, error_message=msg), 400

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = secure_filename(image.filename) or "leaf.jpg"
    filename = f"temp_{uuid.uuid4().hex}_{safe_name}"
    save_path = UPLOAD_DIR / filename

    try:
        image.save(str(save_path))
        raw_label, confidence = predictor.predict_raw(save_path)
        original_filename = image.filename or ""
        prediction_bundle = {}
        for code in ("en", "hi"):
            formatted_pred = format_prediction(raw_label, confidence=confidence, lang=code)
            entry = formatted_pred.to_dict()
            entry["reference"] = reference_check(
                save_path,
                original_filename,
                raw_label,
                formatted_pred,
                predictor.labels,
                lang=code,
            )
            prediction_bundle[code] = entry
        reference_bundle = {
            code: prediction_bundle[code]["reference"] for code in ("en", "hi")
        }
    except Exception as exc:
        app.logger.exception("Failed to process uploaded image")
        if is_fetch:
            return jsonify({"ok": False, "error": str(exc)}), 500
        return _render_page(lang, error_message=str(exc)), 500

    image_url = f"/uploadimages/{filename}"
    if is_fetch:
        resp = make_response(
            jsonify(
                {
                    "ok": True,
                    "imagepath": image_url,
                    "prediction_bundle": prediction_bundle,
                    "lang": lang,
                }
            )
        )
    else:
        resp = make_response(
            _render_page(
                lang,
                result=True,
                imagepath=image_url,
                prediction=raw_label,
                formatted=prediction_bundle[lang],
                reference=reference_bundle[lang],
                prediction_bundle=prediction_bundle,
            )
        )
    resp.set_cookie(LANG_COOKIE, lang, max_age=60 * 60 * 24 * 365, samesite="Lax")
    return resp


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
