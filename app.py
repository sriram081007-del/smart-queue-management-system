import streamlit as st
import sqlite3
from datetime import datetime
import qrcode
from io import BytesIO

st.set_page_config(page_title="Smart Queue System", page_icon="🎫", layout="wide")

DB_FILE = "queue.db"
AVG_SERVICE_TIME_MINS = 3

# --- DATABASE SETUP ---
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            token INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            status TEXT NOT NULL,
            joined_at TEXT NOT NULL,
            completed_at TEXT
        )
    """)
    # Start token numbers from 101 if table is empty
    c.execute("SELECT COUNT(*) FROM tickets")
    if c.fetchone()[0] == 0:
        c.execute("INSERT INTO sqlite_sequence (name, seq) VALUES ('tickets', 100)")
    conn.commit()
    conn.close()

def add_ticket(name, category):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    joined_at = datetime.now().strftime("%I:%M %p")
    c.execute(
        "INSERT INTO tickets (name, category, status, joined_at) VALUES (?, ?, 'waiting', ?)",
        (name, category, joined_at)
    )
    token_id = c.lastrowid
    conn.commit()
    conn.close()
    return token_id

def get_waiting_queue():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # Priority tickets first, then FIFO by token number
    c.execute("""
        SELECT token, name, category, joined_at
        FROM tickets
        WHERE status = 'waiting'
        ORDER BY CASE WHEN category = 'Emergency / Priority' THEN 0 ELSE 1 END, token ASC
    """)
    rows = c.fetchall()
    conn.close()
    return rows

def get_current_serving():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT token, name, category FROM tickets WHERE status = 'serving' LIMIT 1")
    row = c.fetchone()
    conn.close()
    return row

def get_stats():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM tickets WHERE status = 'completed'")
    served = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM tickets WHERE status = 'skipped'")
    skipped = c.fetchone()[0]
    conn.close()
    return served, skipped

def advance_queue(mark_current_as="completed"):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    now_str = datetime.now().strftime("%I:%M %p")
    # Update currently serving ticket
    c.execute(
        "UPDATE tickets SET status = ?, completed_at = ? WHERE status = 'serving'",
        (mark_current_as, now_str)
    )
    # Pick next waiting ticket (Priority first, then lowest token)
    c.execute("""
        SELECT token FROM tickets
        WHERE status = 'waiting'
        ORDER BY CASE WHEN category = 'Emergency / Priority' THEN 0 ELSE 1 END, token ASC
        LIMIT 1
    """)
    next_row = c.fetchone()
    if next_row:
        c.execute("UPDATE tickets SET status = 'serving' WHERE token = ?", (next_row[0],))
    conn.commit()
    conn.close()

def get_recent_history():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        SELECT token, name, category, status, joined_at, completed_at
        FROM tickets
        WHERE status IN ('completed', 'skipped')
        ORDER BY token DESC LIMIT 10
    """)
    rows = c.fetchall()
    conn.close()
    return rows

def reset_all_data():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("DELETE FROM tickets")
    c.execute("UPDATE sqlite_sequence SET seq = 100 WHERE name = 'tickets'")
    conn.commit()
    conn.close()

def generate_qr(data):
    qr = qrcode.make(data)
    buf = BytesIO()
    qr.save(buf, format="PNG")
    return buf.getvalue()

# Initialize DB on startup
init_db()

# --- UI LAYOUT ---
st.title("🎫 Smart Queue Management System")
st.caption("Persistent SQLite Backend • Priority Queue Scheduling • Live QR Tokens")

current_serving = get_current_serving()
waiting_list = get_waiting_queue()
served_count, skipped_count = get_stats()

# Metrics Bar
col1, col2, col3, col4 = st.columns(4)
col1.metric("Now Serving", f"#{current_serving[0]} ({current_serving[1]})" if current_serving else "None")
col2.metric("People Waiting", len(waiting_list))
col3.metric("Est. Wait Time", f"{len(waiting_list) * AVG_SERVICE_TIME_MINS} mins")
col4.metric("Served Today", f"{served_count} (Skipped: {skipped_count})")

st.divider()

left_col, right_col = st.columns([1, 1.3])

with left_col:
    st.subheader("👤 Join Virtual Queue")
    with st.form("join_queue_form", clear_on_submit=True):
        user_name = st.text_input("Enter Your Name")
        priority_type = st.selectbox("Category", ["Normal", "Emergency / Priority"])
        submitted = st.form_submit_button("Get Token", use_container_width=True)

        if submitted:
            if not user_name.strip():
                st.error("Please enter your name!")
            else:
                new_token = add_ticket(user_name.strip(), priority_type)
                st.success(f"Token Generated! Your Token Number is **#{new_token}**")
                st.image(
                    generate_qr(f"Token #{new_token} | Name: {user_name.strip()} | {priority_type}"),
                    width=140,
                    caption="Scan at Counter"
                )
                st.rerun()

with right_col:
    st.subheader("🖥️ Counter Admin Panel")
    btn_col1, btn_col2, btn_col3 = st.columns([1.2, 1.2, 0.8])

    with btn_col1:
        if st.button("Call Next Token ➡️", type="primary", use_container_width=True):
            advance_queue("completed")
            st.rerun()

    with btn_col2:
        if st.button("Skip / No-Show ⏭️", use_container_width=True):
            advance_queue("skipped")
            st.rerun()

    with btn_col3:
        if st.button("Reset 🔄", use_container_width=True):
            reset_all_data()
            st.rerun()

    tab1, tab2 = st.tabs(["⏳ Live Waiting List", "📜 Served / Skipped History"])

    with tab1:
        if not waiting_list:
            st.info("No one is currently waiting in the queue.")
        else:
            for idx, (token, name, category, joined_at) in enumerate(waiting_list):
                wait_mins = (idx + 1) * AVG_SERVICE_TIME_MINS
                badge = "🔴 PRIORITY" if category != "Normal" else "🟢 Normal"
                st.write(f"**#{token}** — {name} | {badge} | Joined: {joined_at} | *Est. Wait: {wait_mins} mins*")

    with tab2:
        history = get_recent_history()
        if not history:
            st.caption("No completed or skipped tokens yet.")
        else:
            for token, name, category, status, joined_at, completed_at in history:
                status_icon = "✅ Served" if status == "completed" else "⚠️ Skipped"
                st.write(f"**#{token}** — {name} ({category}) | {status_icon} at {completed_at}")