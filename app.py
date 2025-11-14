import streamlit as st
import requests

st.title("Idea Rating System (Test Version)")

WEB_APP_URL = "https://script.google.com/macros/s/AKfycbwQiuPt0UmMTrgo5N0sNrBH8Inf_iS_qkplMqCcnLOVO96k72_YDaXfOrcsmCTk1x2BeA/exec"

with st.form("idea_form"):
    idea_title = st.text_input("Enter the idea:")

    outreach = st.checkbox("Is there outreach potential?")
    done_before = st.checkbox("Has this been done previously?")
    strong = st.checkbox("Is it a strong idea?")

    submit = st.form_submit_button("Submit anonymously")

if submit:
    if idea_title.strip() == "":
        st.error("Please enter an idea title.")
    else:
        payload = {
            "idea_title": idea_title,
            "outreach": outreach,
            "done_before": done_before,
            "strong": strong
        }

        try:
            r = requests.post(WEB_APP_URL, json=payload)

            if r.status_code == 200:
                st.success("Submitted successfully! Your vote is anonymous.")
            else:
                st.error(f"Error: {r.text}")

        except Exception as e:
            st.error(f"Network error: {e}")
