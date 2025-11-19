import streamlit as st
import re
import uuid
import datetime

st.set_page_config(page_title="Email Monitoring Simulator", layout="centered")

# Initialize logs
if "email_logs" not in st.session_state:
    st.session_state.email_logs = []

st.title("📧 Email Monitoring Simulator (Safe Version)")
st.write("This system monitors emails without opening or displaying content. It scans for red flags and alerts the manager if needed.")

st.header("✉️ Prepare Email")

sender = st.text_input("Sender Email")
receiver = st.text_input("Receiver Email")
subject = st.text_input("Subject")
body = st.text_area("Email Body (will be scanned but not displayed)")
attachment = st.file_uploader("Upload Attachment", type=None)

if st.button("Send Email"):
    flags = []
    risk_score = 0

    # Generate email ID
    email_id = str(uuid.uuid4())[:8]
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # ---- 1. Attachment Checks ----
    if attachment:
        file_size_mb = len(attachment.getvalue()) / (1024 * 1024)

        # Size check
        if file_size_mb > 2:
            flags.append(f"Large attachment ({file_size_mb:.2f} MB)")
            risk_score += 1

        # Image detection
        file_type = attachment.type.lower()
        if any(ext in file_type for ext in ["png", "jpg", "jpeg"]):
            flags.append("Image attachment detected")
            risk_score += 1

    # ---- 2. Phone Number Detection ----
    phone_pattern = r"(\+?\d[\d -]{8,12}\d)"
    if re.search(phone_pattern, body):
        flags.append("Phone number detected")
        risk_score += 1

    # ---- 3. Financial Number Detection ----
    financial_number = r"(\₹?\$?\d{4,})"
    if re.search(financial_number, body):
        flags.append("Financial number detected")
        risk_score += 1

    # ---- 4. Financial Words ----
    financial_words = ["thousand", "lakh", "crore", "million", "billion"]
    if any(word in body.lower() for word in financial_words):
        flags.append("Financial word detected")
        risk_score += 1

    # ---- Risk Level ----
    if risk_score == 0:
        risk_level = "Safe"
    elif risk_score <= 2:
        risk_level = "Medium Risk"
    else:
        risk_level = "High Risk"

    # ---- Manager Notification ----
    manager_alert = risk_score > 0

    # ---- Save Log ----
    st.session_state.email_logs.append({
        "id": email_id,
        "sender": sender,
        "receiver": receiver,
        "subject": subject,
        "flags": flags,
        "risk": risk_level,
        "time": timestamp
    })

    # ---- Output Section ----
    st.subheader("📌 Email Scan Result")
    st.write(f"**Email ID:** {email_id}")
    st.write(f"**Risk Level:** {risk_level}")

    if flags:
        st.write("### ⚠️ Flags Detected:")
        for f in flags:
            st.write(f"- {f}")
    else:
        st.write("No issues detected. Email is safe.")

    if manager_alert:
        st.error("🚨 Manager has been notified about this suspicious email.")
    else:
        st.success("✔️ No alert needed.")


# ---- Logs Section ----
st.header("📜 Email Logs")
for log in st.session_state.email_logs:
    with st.expander(f"Email ID: {log['id']} | Risk: {log['risk']}"):
        st.write(f"**Sender:** {log['sender']}")
        st.write(f"**Receiver:** {log['receiver']}")
        st.write(f"**Subject:** {log['subject']}")
        st.write("**Flags:**", log["flags"])
        st.write(f"**Timestamp:** {log['time']}")
