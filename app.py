import streamlit as st
import requests
import pandas as pd

if st.experimental_get_query_params().get("refresh"):
    st.experimental_set_query_params()  # clear refresh param
st.set_page_config(page_title="Reactive Idea Board", layout="centered")

WEB_APP_URL = "https://script.google.com/macros/s/AKfycbzU1JG6wYvmM_RISLDrjCgeYPIzZcPpWwY0yyUN2y03qs_zK2FgSUyDgFk7fJKZ8t69/exec"

# Secret code for discussion mode
DISCUSSION_CODE = st.secrets["discussion_password"]  # set in Streamlit secrets

st.title("Reactive Idea Management")

# Sidebar navigation
mode = st.sidebar.radio("Choose a mode", ["Add Idea", "Discuss Ideas"])

# ------------------------------------------------------
# MODE 1 — ADD IDEA (anyone can use)
# ------------------------------------------------------
if mode == "Add Idea":
    st.header("Submit a New Idea")

    with st.form("idea_form"):
        idea_title = st.text_input("Idea Title")
        idea_description = st.text_area("Short Description")
        idea_notes = st.text_area("Optional Notes (links, examples, etc.)")
        submit = st.form_submit_button("Submit Idea")

    if submit:
        if idea_title.strip() == "":
            st.error("Please enter an idea title.")
        else:
            payload = {
                "idea_title": idea_title,
                "idea_description": idea_description,
                "idea_notes": idea_notes
            }

            try:
                r = requests.post(WEB_APP_URL, json=payload)
                if r.status_code == 200:
                    st.success("Idea submitted successfully!")
                else:
                    st.error(f"Error: {r.text}")
            except Exception as e:
                st.error(f"Network Error: {e}")

# ------------------------------------------------------
# MODE 2 — DISCUSS IDEAS (restricted)
# ------------------------------------------------------
elif mode == "Discuss Ideas":
    st.header("Enter Discussion Access Code")

    code_input = st.text_input("Access Code", type="password")

    if code_input == "":
        st.stop()

    if code_input != DISCUSSION_CODE:
        st.error("Incorrect code.")
        st.stop()

    st.success("Access granted ✔")

    st.header("Discussion Mode")

    # Load ideas from Google Sheet
    sheet_url = st.secrets["google_sheet_csv_url"]  # publish sheet as CSV
    df = pd.read_csv(sheet_url)

    # Maintain position using session state
    if "pos" not in st.session_state:
        st.session_state.pos = 0

    # Ensure position doesn't go beyond list
    if st.session_state.pos >= len(df):
        st.warning("No more ideas to show.")
        st.stop()

    # Get current idea
    idea = df.iloc[st.session_state.pos]

    st.subheader(f"Idea {st.session_state.pos + 1} of {len(df)}")
    st.write(f"### **{idea['Idea Title']}**")
    st.write(idea["Description"])
    st.write("---")
    st.write("Notes:")
    st.write(idea["Notes"])

    # Next button
    if st.button("Next Idea ➜"):
        st.session_state.pos += 1
        st.session_state.trigger = True
        st.write("")  # harmless, prevents cloud crash
        st.experimental_set_query_params(refresh="true")

