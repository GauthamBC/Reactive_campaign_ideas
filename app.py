import streamlit as st
import requests
import pandas as pd

# Clear refresh flag for safe reruns
if st.experimental_get_query_params().get("refresh"):
    st.experimental_set_query_params()

st.set_page_config(page_title="Reactive Idea Board", layout="centered")

WEB_APP_URL = "https://script.google.com/macros/s/AKfycbzU1JG6wYvmM_RISLDrjCgeYPIzZcPpWwY0yyUN2y03qs_zK2FgSUyDgFk7fJKZ8t69/exec"

# Secret code for discussion mode
DISCUSSION_CODE = st.secrets["discussion_password"]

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
                "idea_notes": idea_notes,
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
    sheet_url = st.secrets["google_sheet_csv_url"]

    try:
        df = pd.read_csv(sheet_url)
    except Exception as e:
        st.error("Failed to load Google Sheet CSV. Check your published URL.")
        st.write(str(e))
        st.stop()

    # Debug info (can be removed later)
    st.write("DEBUG → CSV Columns:", list(df.columns))
    st.write("DEBUG → CSV Shape:", df.shape)

    if len(df) == 0:
        st.error("No ideas found in your sheet.")
        st.stop()

    # Reset position when entering discussion mode
    if "pos" not in st.session_state or st.session_state.pos >= len(df):
        st.session_state.pos = 0

    # Current idea row
    idea = df.iloc[st.session_state.pos]

    # SAFE column access (by index)
    idea_title = idea.iloc[2] if len(idea) > 2 else ""
    idea_description = idea.iloc[3] if len(idea) > 3 else ""
    idea_notes = idea.iloc[4] if len(idea) > 4 else ""

    # Display idea
    st.subheader(f"Idea {st.session_state.pos + 1} of {len(df)}")
    st.write(f"### **{idea_title}**")
    st.write(idea_description)
    st.write("---")
    st.write("Notes:")
    st.write(idea_notes)

    # Next button — NO rerun needed
    if st.button("Next Idea ➜", key=f"next_{st.session_state.pos}"):
        st.session_state.pos += 1
        if st.session_state.pos >= len(df):
            st.success("You've reached the end of the ideas! 🎉")
        st.experimental_set_query_params(refresh=str(st.session_state.pos))
