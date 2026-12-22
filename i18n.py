from __future__ import annotations

from typing import Any

SUPPORTED_LANGUAGES = ("en", "hi")
DEFAULT_LANGUAGE = "en"

CROPS_LIST: dict[str, list[str]] = {
    "en": [
        "Apple",
        "Blueberry",
        "Cherry",
        "Corn",
        "Grape",
        "Orange",
        "Peach",
        "Bell Pepper",
        "Potato",
        "Raspberry",
        "Soybean",
        "Squash",
        "Strawberry",
        "Tomato",
    ],
    "hi": [
        "सेब",
        "ब्लूबेरी",
        "चेरी",
        "मक्का",
        "अंगूर",
        "संतरा",
        "आड़ू",
        "शिमला मिर्च",
        "आलू",
        "रास्पबेरी",
        "सोयाबीन",
        "स्क्वैश",
        "स्ट्रॉबेरी",
        "टमाटर",
    ],
}

UI_STRINGS: dict[str, dict[str, str]] = {
    "en": {
        "app_title": "AgroVision AI — Plant Disease Recognition",
        "meta_description": "AgroVision AI — Minimal AI-powered plant disease recognition from leaf photos.",
        "header_badge": "39 Classes · Leaf Diagnostics",
        "desktop_subtitle": "Leaf Diagnostics",
        "eyebrow": "AI Plant Diagnostics",
        "hero_title": "Identify plant diseases in seconds.",
        "hero_subtitle": (
            "Upload a clear photo of a single leaf to detect potential diseases, "
            "understand the cause, and get treatment guidance."
        ),
        "upload_title": "Upload leaf image",
        "upload_title_another": "Analyze another image",
        "upload_hint": "PNG or JPG, ideally well-lit and centered on one leaf.",
        "dropzone_link": "Click to upload",
        "dropzone_or": "or drag and drop",
        "dropzone_formats": "JPG or PNG image",
        "remove": "Remove",
        "analyze_btn": "Analyze Leaf",
        "analyzing_btn": "Analyzing...",
        "scan_another_btn": "Scan another leaf",
        "cause_label": "Cause",
        "cure_label": "Recommended Action",
        "crops_title": "Supported Crops",
        "crops_count": "14 species",
        "footer_brand": "AgroVision AI · Plant Disease Recognition System",
        "footer_tip": "For best results, photograph a single leaf against a plain background.",
        "footer_credit": "Developed & model trained by Arun Anand",
        "footer_coded_by": "Project coded by",
        "footer_coded_name": "Arun Anand",
        "footer_guided_by": "Guided by",
        "footer_guided_name": "Mr. Kanhaiya Pandey Sir",
        "err_invalid_type": "Please choose a valid PNG or JPG image file.",
        "err_no_file": "Please select a leaf image before analyzing.",
        "err_file_read": "Could not read the selected file. Please choose the image again.",
        "err_upload_failed": "Upload failed. Please check that the server is running and try again.",
        # Loading experience
        "loading_title": "Analyzing leaf image…",
        "loading_step_1": "Uploading image…",
        "loading_step_2": "Running neural network analysis…",
        "loading_step_3": "Checking reference disease patterns…",
        "loading_step_4": "Preparing diagnosis…",
        # Reference check
        "ref_title": "Reference Check",
        "ref_actual_label": "Actual (reference)",
        "ref_predicted_label": "Model prediction",
        "ref_match": "Matched",
        "ref_mismatch": "Mismatch",
        "ref_consistent": "Consistent",
        "ref_review": "Needs review",
        "ref_note_match": "Reference check passed — the model prediction matches the actual label.",
        "ref_note_mismatch": "Reference check failed — the model prediction differs from the actual label.",
        "ref_note_consistent": "The independent reference analysis agrees with the model prediction.",
        "ref_note_review": "The reference check differs from the model prediction — please verify manually.",
        "ref_source_filename": "Actual label read from the uploaded file name: {filename}",
        "ref_source_visual": "No label in the file name, so an independent leaf-colour reference check was used (lesion coverage: {pct}%).",
        "ref_source_visual_unavailable": "Reference check could not read the image for independent analysis.",
        "ref_actual_healthy": "Healthy leaf",
        "ref_actual_diseased": "Diseased leaf",
        "ref_actual_no_leaf": "No leaf detected",
        "ref_actual_unknown": "Unable to analyze",
        "ref_coverage": "Lesion coverage: {pct}%",
        # Desktop specific
        "status_loading_model": "Loading model...",
        "status_model_ready": "Model ready",
        "status_model_unavailable": "Model unavailable",
        "theme_light": "Light",
        "theme_dark": "Dark",
        "leaf_image_title": "Leaf Image",
        "leaf_image_formats": "JPG or PNG",
        "select_leaf_prompt": "Select a leaf photo",
        "select_leaf_sub": "Choose a clear, well-lit photo of a single leaf.",
        "browse_btn": "Browse Image",
        "change_btn": "Change",
        "clear_btn": "Clear",
        "diagnosis_title": "Diagnosis",
        "diagnosis_meta": "14 species · 39 classes",
        "ready_title": "Ready for leaf analysis",
        "ready_desc": (
            "Select a leaf image on the left and click Analyze Leaf to identify "
            "potential plant diseases, their cause, and recommended treatment."
        ),
        "analyzing_title": "Analyzing leaf image...",
        "analyzing_desc": "Running neural network classification on your selected image.",
        "btn_model_loading": "Loading Model...",
        "btn_model_unavailable": "Model Unavailable",
        "err_model_load_title": "Model could not be loaded",
        "err_open_image_title": "Could not open image",
        "err_analysis_failed_title": "Analysis failed",
        "retry_model_btn": "Retry Model Load",
        "confidence_suffix": "% confidence",
        "status_healthy": "Healthy",
        "status_alert": "Disease Detected",
        "status_neutral": "No Leaf Detected",
        "status_complete": "Analysis Complete",
        "plant_background": "Background",
        "plant_generic": "Plant",
        "cond_no_leaf": "No plant foliage detected",
    },
    "hi": {
        "app_title": "AgroVision AI — पौधों के रोग की पहचान",
        "meta_description": "AgroVision AI — पत्तियों की तस्वीर से पौधों के रोग की एआई आधारित पहचान।",
        "header_badge": "39 श्रेणियाँ · पत्ती जांच",
        "desktop_subtitle": "पत्ती रोग जांच",
        "eyebrow": "एआई पौधा रोग निदान",
        "hero_title": "कुछ ही सेकंड में पौधों के रोग की पहचान करें।",
        "hero_subtitle": (
            "रोग की पहचान, उसका कारण और उचित उपचार जानने के लिए किसी एक पत्ती की "
            "साफ तस्वीर अपलोड करें।"
        ),
        "upload_title": "पत्ती की तस्वीर अपलोड करें",
        "upload_title_another": "दूसरी तस्वीर जांचें",
        "upload_hint": "PNG या JPG तस्वीर, अच्छी रोशनी में एक पत्ती पर केंद्रित।",
        "dropzone_link": "अपलोड करने के लिए क्लिक करें",
        "dropzone_or": "या यहाँ खींचकर छोड़ें",
        "dropzone_formats": "JPG या PNG तस्वीर",
        "remove": "हटाएँ",
        "analyze_btn": "पत्ती की जांच करें",
        "analyzing_btn": "जांच हो रही है...",
        "scan_another_btn": "दूसरी पत्ती जांचें",
        "cause_label": "रोग का कारण",
        "cure_label": "सुझाया गया उपचार",
        "crops_title": "समर्थित फसलें",
        "crops_count": "14 प्रजातियाँ",
        "footer_brand": "AgroVision AI · पौधा रोग पहचान प्रणाली",
        "footer_tip": "बेहतर परिणाम के लिए सादी पृष्ठभूमि के सामने एक पत्ती की तस्वीर लें।",
        "footer_credit": "अरुण आनंद (Arun Anand) द्वारा विकसित एवं मॉडल प्रशिक्षित",
        "footer_coded_by": "परियोजना कोडिंग",
        "footer_coded_name": "अरुण आनंद",
        "footer_guided_by": "मार्गदर्शन",
        "footer_guided_name": "श्री कन्हैया पांडेय सर",
        "err_invalid_type": "कृपया एक मान्य PNG या JPG तस्वीर चुनें।",
        "err_no_file": "जांच से पहले कृपया पत्ती की एक तस्वीर चुनें।",
        "err_file_read": "चयनित फ़ाइल पढ़ी नहीं जा सकी। कृपया तस्वीर दोबारा चुनें।",
        "err_upload_failed": "अपलोड विफल रहा। कृपया जांचें कि सर्वर चल रहा है और फिर प्रयास करें।",
        # Loading experience
        "loading_title": "पत्ती की तस्वीर का विश्लेषण हो रहा है…",
        "loading_step_1": "तस्वीर अपलोड हो रही है…",
        "loading_step_2": "न्यूरल नेटवर्क विश्लेषण चल रहा है…",
        "loading_step_3": "संदर्भ रोग पैटर्न की जाँच हो रही है…",
        "loading_step_4": "निदान तैयार हो रहा है…",
        # Reference check
        "ref_title": "संदर्भ जाँच",
        "ref_actual_label": "वास्तविक (संदर्भ)",
        "ref_predicted_label": "मॉडल का अनुमान",
        "ref_match": "मेल खाता है",
        "ref_mismatch": "मेल नहीं खाता",
        "ref_consistent": "सुसंगत",
        "ref_review": "समीक्षा आवश्यक",
        "ref_note_match": "संदर्भ जाँच सफल — मॉडल का अनुमान वास्तविक लेबल से मेल खाता है।",
        "ref_note_mismatch": "संदर्भ जाँच असफल — मॉडल का अनुमान वास्तविक लेबल से भिन्न है।",
        "ref_note_consistent": "स्वतंत्र संदर्भ विश्लेषण मॉडल के अनुमान से सहमत है।",
        "ref_note_review": "संदर्भ जाँच मॉडल के अनुमान से भिन्न है — कृपया मैन्युअल रूप से जाँच करें।",
        "ref_source_filename": "वास्तविक लेबल अपलोड की गई फ़ाइल के नाम से लिया गया: {filename}",
        "ref_source_visual": "फ़ाइल नाम में लेबल नहीं था, इसलिए स्वतंत्र पत्ती-रंग संदर्भ जाँच का उपयोग किया गया (प्रभावित क्षेत्र: {pct}%)।",
        "ref_source_visual_unavailable": "स्वतंत्र विश्लेषण के लिए संदर्भ जाँच छवि नहीं पढ़ सकी।",
        "ref_actual_healthy": "स्वस्थ पत्ती",
        "ref_actual_diseased": "रोगग्रस्त पत्ती",
        "ref_actual_no_leaf": "कोई पत्ती नहीं मिली",
        "ref_actual_unknown": "विश्लेषण संभव नहीं",
        "ref_coverage": "प्रभावित क्षेत्र: {pct}%",
        # Desktop specific
        "status_loading_model": "मॉडल लोड हो रहा है...",
        "status_model_ready": "मॉडल तैयार है",
        "status_model_unavailable": "मॉडल उपलब्ध नहीं है",
        "theme_light": "लाइट",
        "theme_dark": "डार्क",
        "leaf_image_title": "पत्ती की तस्वीर",
        "leaf_image_formats": "JPG या PNG",
        "select_leaf_prompt": "पत्ती की तस्वीर चुनें",
        "select_leaf_sub": "किसी एक पत्ती की साफ और अच्छी रोशनी वाली तस्वीर चुनें।",
        "browse_btn": "तस्वीर चुनें",
        "change_btn": "बदलें",
        "clear_btn": "साफ करें",
        "diagnosis_title": "रोग निदान",
        "diagnosis_meta": "14 प्रजातियाँ · 39 श्रेणियाँ",
        "ready_title": "जांच के लिए तैयार",
        "ready_desc": (
            "बाईं ओर पत्ती की तस्वीर चुनें और रोग की पहचान, कारण तथा उपचार जानने के लिए "
            "\"पत्ती की जांच करें\" पर क्लिक करें।"
        ),
        "analyzing_title": "पत्ती की जांच हो रही है...",
        "analyzing_desc": "चयनित तस्वीर का न्यूरल नेटवर्क द्वारा विश्लेषण किया जा रहा है।",
        "btn_model_loading": "मॉडल लोड हो रहा है...",
        "btn_model_unavailable": "मॉडल उपलब्ध नहीं",
        "err_model_load_title": "मॉडल लोड नहीं हो सका",
        "err_open_image_title": "तस्वीर खोली नहीं जा सकी",
        "err_analysis_failed_title": "जांच विफल रही",
        "retry_model_btn": "मॉडल फिर से लोड करें",
        "confidence_suffix": "% सटीकता",
        "status_healthy": "स्वस्थ",
        "status_alert": "रोग की पहचान हुई",
        "status_neutral": "पत्ती नहीं मिली",
        "status_complete": "जांच पूर्ण",
        "plant_background": "पृष्ठभूमि",
        "plant_generic": "पौधा",
        "cond_no_leaf": "पौधे की कोई पत्ती नहीं मिली",
    },
}

DISEASE_TRANSLATIONS_HI: dict[str, dict[str, str]] = {
    "Apple___Apple_scab": {
        "plant": "सेब",
        "condition": "सेब का पपड़ी रोग (एप्पल स्कैब)",
        "cause": "वेंटूरिया इनएक्वलिस (Venturia inaequalis) नामक फफूंद। ठंडा और नम मौसम इस रोग के लिए अनुकूल होता है।",
        "cure": "फफूंदनाशक (फंगीसाइड) और रोग-प्रतिरोधी सेब की किस्मों का उपयोग करें। संक्रमित पत्तियों को तोड़कर नष्ट कर दें।",
    },
    "Apple___Black_rot": {
        "plant": "सेब",
        "condition": "काला सड़न रोग (ब्लैक रॉट)",
        "cause": "बोट्रियोस्फेयरिया ऑब्टुसा (Botryosphaeria obtusa) नामक फफूंद के कारण।",
        "cure": "संक्रमित टहनियों और हिस्सों की छंटाई करके हटाएँ। बढ़वार के मौसम में फफूंदनाशक का छिड़काव करें।",
    },
    "Apple___Cedar_apple_rust": {
        "plant": "सेब",
        "condition": "देवदार-सेब रतुआ रोग (सीडर एप्पल रस्ट)",
        "cause": "जिम्नोस्पोरैंगियम जुनिपेरी-वर्जिनियानी फफूंद। इसके जीवन चक्र के लिए पास में जुनिपर/देवदार के पौधे वैकल्पिक पोषक के रूप में आवश्यक होते हैं।",
        "cure": "आस-पास मौजूद जुनिपर के मेजबान पौधों को हटाएँ। रोग-प्रतिरोधी किस्में लगाएँ और फफूंदनाशक का प्रयोग करें।",
    },
    "Apple___healthy": {
        "plant": "सेब",
        "condition": "स्वस्थ",
        "cause": "कोई रोग मौजूद नहीं है।",
        "cure": "पौधे के सर्वोत्तम स्वास्थ्य के लिए नियमित देखभाल और अच्छी कृषि पद्धतियाँ बनाए रखें।",
    },
    "Background_without_leaves": {
        "plant": "पृष्ठभूमि",
        "condition": "पौधे की कोई पत्ती नहीं मिली",
        "cause": "तस्वीर में कोई पौधा या पत्ती दिखाई नहीं दे रही है।",
        "cure": "कृपया किसी पौधे की पत्ती की साफ तस्वीर अपलोड करें।",
    },
    "Blueberry___healthy": {
        "plant": "ब्लूबेरी",
        "condition": "स्वस्थ",
        "cause": "कोई रोग मौजूद नहीं है।",
        "cure": "पौधे के सर्वोत्तम स्वास्थ्य के लिए नियमित देखभाल और अच्छी कृषि पद्धतियाँ बनाए रखें।",
    },
    "Cherry___Powdery_mildew": {
        "plant": "चेरी",
        "condition": "चूर्णिल आसिता (पाउडरी मिल्ड्यू)",
        "cause": "पोडोस्फेरा क्लैंडेस्टिना (Podosphaera clandestina) नामक फफूंद।",
        "cure": "सल्फर-आधारित या उपयुक्त फफूंदनाशक उपचार का छिड़काव करें। पौधों के बीच हवा का अच्छा संचार सुनिश्चित करें।",
    },
    "Cherry___healthy": {
        "plant": "चेरी",
        "condition": "स्वस्थ",
        "cause": "कोई रोग मौजूद नहीं है।",
        "cure": "पौधे के सर्वोत्तम स्वास्थ्य के लिए नियमित देखभाल और अच्छी कृषि पद्धतियाँ बनाए रखें।",
    },
    "Corn___Cercospora_leaf_spot Gray_leaf_spot": {
        "plant": "मक्का",
        "condition": "सर्कोस्पोरा पत्ती धब्बा (ग्रे लीफ स्पॉट)",
        "cause": "सर्कोस्पोरा ज़ी-मेडिस (Cercospora zeae-maydis) नामक फफूंद।",
        "cure": "रोग-प्रतिरोधी संकर किस्में लगाएँ और आवश्यकतानुसार फफूंदनाशक का छिड़काव करें।",
    },
    "Corn___Common_rust": {
        "plant": "मक्का",
        "condition": "सामान्य रतुआ (कॉमन रस्ट)",
        "cause": "पक्सिनिया सोरघी (Puccinia sorghi) नामक फफूंद।",
        "cure": "फफूंदनाशक का छिड़काव करें और रोग-प्रतिरोधी किस्मों की बुवाई करें।",
    },
    "Corn___Northern_Leaf_Blight": {
        "plant": "मक्का",
        "condition": "उत्तरी पत्ती झुलसा (नॉर्दर्न लीफ ब्लाइट)",
        "cause": "एक्ससेरोहिलम टर्सिकम (Exserohilum turcicum) नामक फफूंद।",
        "cure": "रोग-प्रतिरोधी किस्मों का उपयोग करें और फफूंदनाशक दवाओं का छिड़काव करें।",
    },
    "Corn___healthy": {
        "plant": "मक्का",
        "condition": "स्वस्थ",
        "cause": "कोई रोग मौजूद नहीं है।",
        "cure": "पौधे के सर्वोत्तम स्वास्थ्य के लिए नियमित देखभाल और अच्छी कृषि पद्धतियाँ बनाए रखें।",
    },
    "Grape___Black_rot": {
        "plant": "अंगूर",
        "condition": "काला सड़न रोग (ब्लैक रॉट)",
        "cause": "गिग्नार्डिया बिडवेली (Guignardia bidwellii) नामक फफूंद।",
        "cure": "संक्रमित हिस्सों की छंटाई करें और उपयुक्त फफूंदनाशक का छिड़काव करें।",
    },
    "Grape___Esca_(Black_Measles)": {
        "plant": "अंगूर",
        "condition": "एस्का (ब्लैक मीज़ल्स)",
        "cause": "फियोमोनिएला क्लैमाइडोस्पोरा (Phaeomoniella chlamydospora) सहित फफूंद का समूह।",
        "cure": "संक्रमित लकड़ी/टहनियों को हटाएँ। बेलों को चोट या कटने से बचाएँ।",
    },
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": {
        "plant": "अंगूर",
        "condition": "पत्ती झुलसा (आइसैरियोप्सिस लीफ स्पॉट)",
        "cause": "स्यूडोसर्कोस्पोरा विटिस (Pseudocercospora vitis) नामक फफूंद।",
        "cure": "फफूंदनाशक का छिड़काव करें और बागान की साफ-सफाई बनाए रखें।",
    },
    "Grape___healthy": {
        "plant": "अंगूर",
        "condition": "स्वस्थ",
        "cause": "कोई रोग मौजूद नहीं है।",
        "cure": "पौधे के सर्वोत्तम स्वास्थ्य के लिए नियमित देखभाल और अच्छी कृषि पद्धतियाँ बनाए रखें।",
    },
    "Orange___Haunglongbing_(Citrus_greening)": {
        "plant": "संतरा",
        "condition": "हुआंगलोंगबिंग (सिट्रस ग्रीनिंग)",
        "cause": "कैंडिडैटस लिबेरिबैक्टर (Candidatus Liberibacter) जीवाणु, जो सिलिड (psyllid) कीटों द्वारा फैलता है।",
        "cure": "सिलिड कीटों की आबादी को नियंत्रित करें और गंभीर रूप से संक्रमित पेड़ों को हटा दें।",
    },
    "Peach___Bacterial_spot": {
        "plant": "आड़ू",
        "condition": "जीवाणु धब्बा रोग (बैक्टीरियल स्पॉट)",
        "cause": "जैंथोमोनास कैंपेस्ट्रिस (Xanthomonas campestris pv. pruni) नामक जीवाणु।",
        "cure": "रोग-प्रतिरोधी किस्में लगाएँ और तांबा-आधारित (कॉपर) जीवाणुनाशक का उपयोग करें।",
    },
    "Peach___healthy": {
        "plant": "आड़ू",
        "condition": "स्वस्थ",
        "cause": "कोई रोग मौजूद नहीं है।",
        "cure": "पौधे के सर्वोत्तम स्वास्थ्य के लिए नियमित देखभाल और अच्छी कृषि पद्धतियाँ बनाए रखें।",
    },
    "Pepper,_bell___Bacterial_spot": {
        "plant": "शिमला मिर्च",
        "condition": "जीवाणु धब्बा रोग (बैक्टीरियल स्पॉट)",
        "cause": "जैंथोमोनास कैंपेस्ट्रिस (Xanthomonas campestris pv. vesicatoria) नामक जीवाणु।",
        "cure": "तांबा-आधारित (कॉपर) जीवाणुनाशक का प्रयोग करें और रोग-प्रतिरोधी किस्में लगाएँ।",
    },
    "Pepper,_bell___healthy": {
        "plant": "शिमला मिर्च",
        "condition": "स्वस्थ",
        "cause": "कोई रोग मौजूद नहीं है।",
        "cure": "पौधे के सर्वोत्तम स्वास्थ्य के लिए नियमित देखभाल और अच्छी कृषि पद्धतियाँ बनाए रखें।",
    },
    "Potato___Early_blight": {
        "plant": "आलू",
        "condition": "अगेती झुलसा (अर्ली ब्लाइट)",
        "cause": "अल्टरनेरिया सोलानी (Alternaria solani) नामक फफूंद।",
        "cure": "उपयुक्त फफूंदनाशक का छिड़काव करें और फसल चक्र अपनाएँ।",
    },
    "Potato___Late_blight": {
        "plant": "आलू",
        "condition": "पछेती झुलसा (लेट ब्लाइट)",
        "cause": "फाइटोफ्थोरा इन्फेस्टैंस (Phytophthora infestans) नामक रोगजनक।",
        "cure": "रोग-प्रतिरोधी किस्में लगाएँ और समय पर फफूंदनाशक का छिड़काव करें।",
    },
    "Potato___healthy": {
        "plant": "आलू",
        "condition": "स्वस्थ",
        "cause": "कोई रोग मौजूद नहीं है।",
        "cure": "पौधे के सर्वोत्तम स्वास्थ्य के लिए नियमित देखभाल और अच्छी कृषि पद्धतियाँ बनाए रखें।",
    },
    "Raspberry___healthy": {
        "plant": "रास्पबेरी",
        "condition": "स्वस्थ",
        "cause": "कोई रोग मौजूद नहीं है।",
        "cure": "पौधे के सर्वोत्तम स्वास्थ्य के लिए नियमित देखभाल और अच्छी कृषि पद्धतियाँ बनाए रखें।",
    },
    "Soybean___healthy": {
        "plant": "सोयाबीन",
        "condition": "स्वस्थ",
        "cause": "कोई रोग मौजूद नहीं है।",
        "cure": "पौधे के सर्वोत्तम स्वास्थ्य के लिए नियमित देखभाल और अच्छी कृषि पद्धतियाँ बनाए रखें।",
    },
    "Squash___Powdery_mildew": {
        "plant": "स्क्वैश",
        "condition": "चूर्णिल आसिता (पाउडरी मिल्ड्यू)",
        "cause": "एरिसाइफी सिकोरेसीरम (Erysiphe cichoracearum) सहित फफूंद रोगजनक।",
        "cure": "सल्फर-आधारित फफूंदनाशक का छिड़काव करें और पौधों के बीच हवा का अच्छा संचार बनाए रखें।",
    },
    "Strawberry___Leaf_scorch": {
        "plant": "स्ट्रॉबेरी",
        "condition": "पत्ती झुलसा (लीफ स्कॉर्च)",
        "cause": "डिप्लोकार्पन अर्लियानम (Diplocarpon earlianum) नामक फफूंद।",
        "cure": "संक्रमित पत्तियों को हटाएँ और फफूंदनाशक का छिड़काव करें।",
    },
    "Strawberry___healthy": {
        "plant": "स्ट्रॉबेरी",
        "condition": "स्वस्थ",
        "cause": "कोई रोग मौजूद नहीं है।",
        "cure": "पौधे के सर्वोत्तम स्वास्थ्य के लिए नियमित देखभाल और अच्छी कृषि पद्धतियाँ बनाए रखें।",
    },
    "Tomato___Bacterial_spot": {
        "plant": "टमाटर",
        "condition": "जीवाणु धब्बा रोग (बैक्टीरियल स्पॉट)",
        "cause": "जैंथोमोनास (Xanthomonas spp.) नामक जीवाणु।",
        "cure": "तांबा-आधारित (कॉपर) जीवाणुनाशक का छिड़काव करें और फसल चक्र अपनाएँ।",
    },
    "Tomato___Early_blight": {
        "plant": "टमाटर",
        "condition": "अगेती झुलसा (अर्ली ब्लाइट)",
        "cause": "अल्टरनेरिया सोलानी (Alternaria solani) नामक फफूंद।",
        "cure": "फफूंदनाशक का छिड़काव करें और निचली संक्रमित पत्तियों को हटा दें।",
    },
    "Tomato___Late_blight": {
        "plant": "टमाटर",
        "condition": "पछेती झुलसा (लेट ब्लाइट)",
        "cause": "फाइटोफ्थोरा इन्फेस्टैंस (Phytophthora infestans) नामक रोगजनक।",
        "cure": "रोग-प्रतिरोधी किस्में लगाएँ और फफूंदनाशक का छिड़काव करें।",
    },
    "Tomato___Leaf_Mold": {
        "plant": "टमाटर",
        "condition": "पत्ती फफूंद (लीफ मोल्ड)",
        "cause": "पासालोरा फुलवा (Passalora fulva) नामक फफूंद।",
        "cure": "फफूंदनाशक का छिड़काव करें और ग्रीनहाउस/खेत में अच्छा वेंटिलेशन बनाए रखें।",
    },
    "Tomato___Septoria_leaf_spot": {
        "plant": "टमाटर",
        "condition": "सेप्टोरिया पत्ती धब्बा (लीफ स्पॉट)",
        "cause": "सेप्टोरिया लाइकोपर्सिसी (Septoria lycopersici) नामक फफूंद।",
        "cure": "संक्रमित पत्तियों को हटा दें और फफूंदनाशक का छिड़काव करें।",
    },
    "Tomato___Spider_mites Two-spotted_spider_mite": {
        "plant": "टमाटर",
        "condition": "मकड़ी घुन (टू-स्पॉटेड स्पाइडर माइट)",
        "cause": "टेट्रानिकस उर्टिकाई (Tetranychus urticae) नामक मकड़ी घुन।",
        "cure": "माइटिसाइड (घुननाशक) या कीटनाशक साबुन/नीम तेल का उपयोग करें।",
    },
    "Tomato___Target_Spot": {
        "plant": "टमाटर",
        "condition": "टारगेट स्पॉट",
        "cause": "कॉरिनेस्पोरा कैसिकोला (Corynespora cassiicola) नामक फफूंद।",
        "cure": "फफूंदनाशक का छिड़काव करें और पौधों के बीच हवा का अच्छा संचार सुनिश्चित करें।",
    },
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": {
        "plant": "टमाटर",
        "condition": "पीली पत्ती मरोड़ विषाणु (येलो लीफ कर्ल वायरस)",
        "cause": "सफेद मक्खी (व्हाइटफ्लाई) द्वारा फैलने वाला विषाणु।",
        "cure": "सफेद मक्खी की आबादी को नियंत्रित करें और विषाणु-प्रतिरोधी किस्में लगाएँ।",
    },
    "Tomato___Tomato_mosaic_virus": {
        "plant": "टमाटर",
        "condition": "टमाटर मोज़ेक विषाणु (मोज़ेक वायरस)",
        "cause": "संपर्क और दूषित कृषि औजारों के माध्यम से फैलने वाला विषाणु।",
        "cure": "संक्रमित पौधों को हटा दें और उपयोग से पहले औजारों को अच्छी तरह कीटाणुरहित (स्टेरिलाइज) करें।",
    },
    "Tomato___healthy": {
        "plant": "टमाटर",
        "condition": "स्वस्थ",
        "cause": "कोई रोग मौजूद नहीं है।",
        "cure": "पौधे के सर्वोत्तम स्वास्थ्य के लिए नियमित देखभाल और अच्छी कृषि पद्धतियाँ बनाए रखें।",
    },
}


def normalize_lang(lang: str | None) -> str:
    """Return a supported language code, defaulting to English."""
    if lang and lang.lower() in SUPPORTED_LANGUAGES:
        return lang.lower()
    return DEFAULT_LANGUAGE


def get_ui_strings(lang: str | None) -> dict[str, str]:
    """Return UI translation dictionary for the given language."""
    return UI_STRINGS[normalize_lang(lang)]


def get_crops(lang: str | None) -> list[str]:
    """Return supported crop names in the given language."""
    return CROPS_LIST[normalize_lang(lang)]


def get_all_ui_bundle() -> dict[str, dict[str, Any]]:
    """Return combined UI strings and crop lists for all languages (for web JS switching)."""
    return {
        code: {
            "strings": UI_STRINGS[code],
            "crops": CROPS_LIST[code],
        }
        for code in SUPPORTED_LANGUAGES
    }
