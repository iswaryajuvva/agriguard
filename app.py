import streamlit as st
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
import requests

# ===============================
# Load trained model
# ===============================
model = load_model("crop_model.h5")

# Class labels (internal order same as training)
class_labels = ["wheat", "rice", "maize", "sugarcane"]

# ===============================
# Translation Dictionary
# ===============================
translations = {
    "English": {
        "title": "🌱 AgriGuard - Smart Crop Disease Predictor",
        "select_lang": "🌐 Select Language",
        "select_crop": "🌾 Select Crop",
        "upload": "📂 Upload a crop image",
        "predicted": "✅ Predicted Crop",
        "weather": "🌦️ Local Weather Data",
        "tips": "💡 Smart Tips for Farmers",
        "location": "📍 Location",
        "temp": "🌡️ Temperature",
        "humidity": "💧 Humidity",
        "rainfall": "🌧️ Rainfall (last 1h)",
        "crops": {
            "wheat": "Wheat",
            "rice": "Rice",
            "maize": "Maize",
            "sugarcane": "Sugarcane"
        }
    },
    "Telugu": {
        "title": "🌱 అగ్రిగార్డ్ - స్మార్ట్ పంట రోగ సూచిక",
        "select_lang": "🌐 భాషను ఎంచుకోండి",
        "select_crop": "🌾 పంటను ఎంచుకోండి",
        "upload": "📂 పంట ఫోటోని అప్‌లోడ్ చేయండి",
        "predicted": "✅ అంచనా వేసిన పంట",
        "weather": "🌦️ స్థానిక వాతావరణం",
        "tips": "💡 రైతులకు సలహాలు",
        "location": "📍 ప్రదేశం",
        "temp": "🌡️ ఉష్ణోగ్రత",
        "humidity": "💧 తేమ",
        "rainfall": "🌧️ వర్షపాతం (1 గంట)",
        "crops": {
            "wheat": "గోధుమలు",
            "rice": "బియ్యం",
            "maize": "మక్కజొన్న",
            "sugarcane": "చెరకు"
        }
    },
    "Hindi": {
        "title": "🌱 एग्रीगार्ड - स्मार्ट फसल रोग भविष्यवाणी",
        "select_lang": "🌐 भाषा चुनें",
        "select_crop": "🌾 फसल चुनें",
        "upload": "📂 फसल की तस्वीर अपलोड करें",
        "predicted": "✅ अनुमानित फसल",
        "weather": "🌦️ स्थानीय मौसम",
        "tips": "💡 किसानों के लिए सुझाव",
        "location": "📍 स्थान",
        "temp": "🌡️ तापमान",
        "humidity": "💧 नमी",
        "rainfall": "🌧️ वर्षा (1 घंटा)",
        "crops": {
            "wheat": "गेहूं",
            "rice": "धान",
            "maize": "मक्का",
            "sugarcane": "गन्ना"
        }
    }
}

# ===============================
# Streamlit UI
# ===============================
st.set_page_config(page_title="AgriGuard", page_icon="🌱", layout="wide")

language = st.selectbox("🌐 Select Language / భాషను ఎంచుకోండి / भाषा चुनें", ["English", "Telugu", "Hindi"])
txt = translations[language]

st.title(txt["title"])

# ===============================
# File upload
# ===============================
uploaded_file = st.file_uploader(txt["upload"], type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    img_path = "temp.jpg"
    with open(img_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    st.image(img_path, caption=txt["upload"], use_column_width=True)

    # Preprocess
    img = image.load_img(img_path, target_size=(128, 128))
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0) / 255.0

    # Predict
    prediction = model.predict(img_array)
    predicted_class = class_labels[np.argmax(prediction)]

    st.success(f"{txt['predicted']}: **{txt['crops'][predicted_class]}**")

    # ===============================
    # Weather API
    # ===============================
    api_key = "8695f3e18b42ced290a21815a4e46cfe"
    try:
        ip_info = requests.get("https://ipinfo.io").json()
        city = ip_info.get("city", "Unknown")
        loc = ip_info.get("loc", "0,0").split(",")
        lat, lon = loc[0], loc[1]

        url = f"http://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric"
        weather_data = requests.get(url).json()

        temp = weather_data["main"]["temp"]
        humidity = weather_data["main"]["humidity"]
        rainfall = weather_data.get("rain", {}).get("1h", 0)

        st.subheader(txt["weather"])
        st.write(f"{txt['location']}: {city}")
        st.write(f"{txt['temp']}: {temp} °C")
        st.write(f"{txt['humidity']}: {humidity} %")
        st.write(f"{txt['rainfall']}: {rainfall} mm")

        # ===============================
        # Tips + Pesticide Suggestions
        # ===============================
        st.subheader(txt["tips"])

        if predicted_class == "wheat":
            if language == "English":
                st.write("- 🌾 Use fungicides if humidity is high to prevent rust disease.")
                st.write("- 💊 Pesticide: Mancozeb / Propiconazole")
            elif language == "Telugu":
                st.write("- 🌾 అధిక తేమ ఉన్నప్పుడు తుప్పు వ్యాధి నివారించడానికి ఫంగిసైడ్లు వాడండి.")
                st.write("- 💊 మందులు: మాంకోజెబ్ / ప్రొపికోనాజోల్")
            else:
                st.write("- 🌾 अधिक नमी होने पर जंग रोग से बचाने के लिए फफूंदनाशक का उपयोग करें।")
                st.write("- 💊 दवा: मैन्कोज़ेब / प्रोपिकोनाज़ोल")

        elif predicted_class == "rice":
            if language == "English":
                st.write("- 💧 If humidity > 80%, leaf blast risk → spray fungicide.")
                st.write("- 💊 Pesticide: Tricyclazole / Carbendazim")
            elif language == "Telugu":
                st.write("- 💧 తేమ > 80% ఉన్నప్పుడు ఆకుల బ్లాస్ట్ రిస్క్ → ఫంగిసైడ్ స్ప్రే చేయండి.")
                st.write("- 💊 మందులు: ట్రైసైక్లోజోల్ / కార్బెండాజిమ్")
            else:
                st.write("- 💧 नमी > 80% होने पर पत्ती ब्लास्ट का खतरा → फफूंदनाशक का छिड़काव करें।")
                st.write("- 💊 दवा: ट्राइसाइक्लाज़ोल / कार्बेन्डाज़िम")

        elif predicted_class == "maize":
            if language == "English":
                st.write("- 🌽 Ensure proper nitrogen fertilizer for growth.")
                st.write("- 💊 Pesticide: Metalaxyl / Captan")
            elif language == "Telugu":
                st.write("- 🌽 వృద్ధి కోసం సరైన నైట్రోజన్ ఎరువులు ఇవ్వండి.")
                st.write("- 💊 మందులు: మెటాలాక్సిల్ / క్యాప్టన్")
            else:
                st.write("- 🌽 वृद्धि के लिए उचित नाइट्रोजन उर्वरक दें।")
                st.write("- 💊 दवा: मेटालाक्सिल / कैप्टन")

        elif predicted_class == "sugarcane":
            if language == "English":
                st.write("- 💧 Humidity > 70% → red rot risk.")
                st.write("- 💊 Pesticide: Carbendazim / Thiram")
            elif language == "Telugu":
                st.write("- 💧 తేమ > 70% ఉన్నప్పుడు రెడ్ రాట్ రిస్క్ ఉంటుంది.")
                st.write("- 💊 మందులు: కార్బెండాజిమ్ / థిరామ్")
            else:
                st.write("- 💧 नमी > 70% होने पर रेड रॉट का खतरा।")
                st.write("- 💊 दवा: कार्बेन्डाज़िम / थिरम")

    except Exception as e:
        st.error("⚠️ Weather data not available. Please check your internet.")
