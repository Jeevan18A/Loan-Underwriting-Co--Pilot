import streamlit as st
import requests

st.title("🏦 Loan Underwriting Co-Pilot")

st.write("Enter applicant details:")

income = st.number_input("Income")
loan_amount = st.number_input("Loan Amount")
credit_score = st.number_input("Credit Score")

if st.button("Predict"):

    data = {
        "income": income,
        "loan_amount": loan_amount,
        "credit_score": credit_score
    }

    response = requests.post(
        "http://127.0.0.1:8000/predict",
        json=data
    )

    result = response.json()

    st.subheader("Prediction")
    st.write(result["prediction"])

    st.subheader("AI Decision Report")
    st.text(result["report"])