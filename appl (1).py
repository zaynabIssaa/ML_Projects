import streamlit as st
import pandas as pd
import joblib

# ------------------- CONFIG ------------------- #
st.set_page_config(page_title="Mental Health Risk & Support", layout="centered")

# ------------------- MODEL LOADING ------------------- #
model = joblib.load("best_model.pkl")

# ------------------- PAGE UI ------------------- #
st.title("Mental Health Risk Prediction App")
st.markdown("Fill out the form to get your mental health risk level.")

with st.form("mental_health_form"):
    age = st.slider("Age", 18, 70, 30)
    gender = st.selectbox("Gender", ["Male", "Female"])
    employment_status = st.selectbox("Employment Status", ["Employed", "Self-employed", "Student", "Not employed"])
    work_env = st.selectbox("Work Environment", ["On-site", "Remote", "Hybrid"])
    mental_health_history = st.radio("Mental Health History", ["Yes", "No"])
    seeks_treatment = st.radio("Currently Seeks Treatment?", ["Yes", "No"])
    stress_level = st.number_input("Stress Level (0–10)", 0.0, 10.0, 5.0)
    sleep_hours = st.number_input("Average Sleep Hours", 0.0, 24.0, 7.0)
    physical_activity_days = st.number_input("Physical Activity Days per Week", 0.0, 7.0, 3.0)
    anxiety_score = st.number_input("Anxiety Score (0–100)", 0.0, 100.0, 50.0)
    social_support_score = st.number_input("Social Support Score (0–100)", 0.0, 100.0, 50.0)
    productivity_score = st.number_input("Productivity Score (0–100)", 0.0, 100.0, 50.0)
    submitted = st.form_submit_button("Predict")

# ------------------- PREDICTION ------------------- #
if submitted:
    input_data = {
        "age": age,
        "gender": gender,
        "employment_status": employment_status,
        "work_environment": work_env,
        "mental_health_history": mental_health_history,
        "seeks_treatment": seeks_treatment,
        "stress_level": stress_level,
        "sleep_hours": sleep_hours,
        "physical_activity_days": physical_activity_days,
        "anxiety_score": anxiety_score,
        "social_support_score": social_support_score,
        "productivity_score": productivity_score,
    }
    st.session_state.inputs = input_data
    input_df = pd.DataFrame([input_data])
    st.session_state.prediction = model.predict(input_df)[0]
    st.session_state.submitted = True
    st.session_state.show_feedback = False

# ------------------- RESULTS ------------------- #
if st.session_state.get("submitted"):
    prediction = st.session_state.prediction
    inputs = st.session_state.inputs

    risk_levels = {0: "High", 1: "Low", 2: "Moderate"}
    risk_label = risk_levels.get(prediction, "Unknown")
    color_map = {"Low": "#1B5E20", "Moderate": "#FFA000", "High": "#B71C1C"}

    st.markdown(f"""
    <div style='padding: 20px; border-radius: 10px; background-color: {color_map[risk_label]}; color: white; text-align: center; font-weight: bold; font-size: 18px;'>
        Predicted Mental Health Risk Level: {risk_label}
    </div>
    """, unsafe_allow_html=True)

    top_features = [
        ("sleep_hours", inputs["sleep_hours"]),
        ("stress_level", inputs["stress_level"]),
        ("social_support_score", inputs["social_support_score"]),
        ("anxiety_score", inputs["anxiety_score"]),
        ("physical_activity_days", inputs["physical_activity_days"]),
    ]

    st.subheader("Top 5 Factors Influencing Your Risk Prediction")
    for feature, value in top_features:
        st.markdown(f"- **{feature.replace('_', ' ').title()}**: {value}")

    if st.button("Show Personalized Feedback"):
        st.session_state.show_feedback = True

# ------------------- PERSONALIZED FEEDBACK ------------------- #
if st.session_state.get("show_feedback"):
    feedback = []
    
    if risk_label == "Low":
        if inputs["sleep_hours"] >= 7:
            feedback.append("Good job sleeping 7 hours or more! 💤")
        if inputs["physical_activity_days"] >= 4:
            feedback.append("Great job exercising frequently! 🏃‍♂️")
        if inputs["stress_level"] <= 4:
            feedback.append("You're managing stress well! Keep it up. 😊")
        if inputs["social_support_score"] >= 70:
            feedback.append("Strong social connections are helping your mental health. 🤝")
        if inputs["seeks_treatment"] == "Yes":
            feedback.append("You're taking care of your mental health by seeking support. 🧠")

    for feature, value in top_features:
        if feature == "sleep_hours":
            if value < 6:
                feedback.append("You're sleeping less than recommended. Try to get at least 7–8 hours for better mental well-being.")
            elif value > 9:
                feedback.append("Sleeping too much can also affect mood. Aim for a balanced sleep schedule.")
        elif feature == "stress_level" and value > 7:
            feedback.append("High stress levels detected. Consider relaxation techniques like deep breathing or journaling.")
        elif feature == "social_support_score" and value < 50:
            feedback.append("Your social support is limited. Connecting more with friends or loved ones may help.")
        elif feature == "anxiety_score" and value > 70:
            feedback.append("Your anxiety score is high. It may help to talk to a counselor or practice mindfulness.")
        elif feature == "physical_activity_days" and value < 4:
            feedback.append("Increasing physical activity can greatly improve mental health.")

    if risk_label != "Low":
        if inputs["mental_health_history"] == "Yes":
            feedback.append("Given your mental health history, continued attention and care is important.")
        if inputs["seeks_treatment"] == "No":
            feedback.append("You may benefit from seeking professional mental health support.")

    st.subheader("Personalized Feedback")
    if feedback:
        for f in feedback:
            st.markdown(f"- {f}")
    else:
        st.markdown("No concerning patterns found among your top factors. Keep up the good habits!")
