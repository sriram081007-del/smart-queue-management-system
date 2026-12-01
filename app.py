import streamlit as st
import streamlit.components.v1 as components
import sqlite3
import pandas as pd
from datetime import datetime
from urllib.parse import quote
import qrcode
from io import BytesIO

# Detect Zero-Hardware QR scan deep link (?mode=join)
query_params = st.query_params
is_qr_join_mode = query_params.get("mode") == "join"

st.set_page_config(
    page_title="CuraFlow • Universal Smart Queue Hub",
    page_icon="🎫",
    layout="wide",
    initial_sidebar_state="collapsed" if is_qr_join_mode else "expanded"
)

# --- VIBRANT COLORFUL AURORA GLASSMORPHISM UI/UX ---
st.markdown("""
<style>
    /* Colorful Aurora Mesh Background */
    .stApp {
        background:
            radial-gradient(at 0% 0%, rgba(99, 102, 241, 0.38) 0px, transparent 50%),
            radial-gradient(at 100% 0%, rgba(236, 72, 153, 0.30) 0px, transparent 50%),
            radial-gradient(at 100% 100%, rgba(16, 185, 129, 0.28) 0px, transparent 50%),
            radial-gradient(at 0% 100%, rgba(14, 165, 233, 0.34) 0px, transparent 50%),
            linear-gradient(135deg, #0b1120 0%, #161b33 50%, #0f172a 100%);
        background-attachment: fixed;
        color: #f8fafc;
    }

    [data-testid="stSidebar"] {
        background: rgba(15, 23, 42, 0.78) !important;
        backdrop-filter: blur(18px);
        border-right: 1px solid rgba(168, 85, 247, 0.28);
    }

    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2.5rem;
        max-width: 1240px;
    }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Colorful Gradient Hero Banner */
    .hero-banner {
        background: linear-gradient(125deg, rgba(79, 70, 229, 0.55) 0%, rgba(147, 51, 234, 0.45) 45%, rgba(6, 182, 212, 0.45) 100%);
        backdrop-filter: blur(16px);
        border: 1px solid rgba(255, 255, 255, 0.22);
        box-shadow: 0 12px 32px rgba(79, 70, 229, 0.25);
        border-radius: 18px;
        padding: 1.4rem 1.8rem;
        margin-bottom: 1.25rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 1rem;
    }
    .hero-title {
        color: #ffffff;
        font-size: 1.65rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.02em;
        text-shadow: 0 2px 10px rgba(0, 0, 0, 0.25);
    }
    .hero-sub {
        color: #e0e7ff;
        font-size: 0.9rem;
        margin: 0.25rem 0 0 0;
    }
    .hero-pill {
        background: linear-gradient(90deg, #10b981, #06b6d4);
        color: #ffffff;
        padding: 0.4rem 0.95rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 700;
        box-shadow: 0 4px 14px rgba(16, 185, 129, 0.4);
    }

    /* Glass Counter Status Cards */
    .counter-card {
        background: rgba(30, 41, 59, 0.55);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.14);
        border-radius: 15px;
        padding: 1rem 1.2rem;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.2);
    }
    .counter-card.active {
        border-left: 4px solid #34d399;
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.22), rgba(6, 182, 212, 0.14));
        border-color: rgba(52, 211, 153, 0.45);
    }
    .counter-card.idle {
        border-left: 4px solid #818cf8;
        opacity: 0.88;
    }
    .counter-name {
        font-size: 0.76rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #c7d2fe;
        font-weight: 700;
        margin-bottom: 0.25rem;
    }
    .counter-token {
        font-size: 1.32rem;
        font-weight: 800;
        color: #ffffff;
        margin: 0;
    }
    .counter-meta {
        font-size: 0.8rem;
        color: #e2e8f0;
        margin-top: 0.3rem;
    }

    /* Colorful Gradient KPI Strip Cards */
    .kpi-card {
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.16);
        border-radius: 14px;
        padding: 0.9rem 1.1rem;
        text-align: center;
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.18);
    }
    .kpi-blue { background: linear-gradient(135deg, rgba(59, 130, 246, 0.28), rgba(99, 102, 241, 0.22)); }
    .kpi-purple { background: linear-gradient(135deg, rgba(168, 85, 247, 0.28), rgba(236, 72, 153, 0.22)); }
    .kpi-amber { background: linear-gradient(135deg, rgba(245, 158, 11, 0.28), rgba(249, 115, 22, 0.22)); }
    .kpi-emerald { background: linear-gradient(135deg, rgba(16, 185, 129, 0.28), rgba(20, 184, 166, 0.22)); }

    .kpi-label {
        font-size: 0.74rem;
        color: #e2e8f0;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        font-weight: 600;
        margin-bottom: 0.2rem;
    }
    .kpi-val {
        font-size: 1.48rem;
        font-weight: 800;
        color: #ffffff;
    }
    .kpi-sub {
        font-size: 0.75rem;
        color: #bae6fd;
        margin-top: 0.15rem;
    }

    /* Queue Row Cards */
    .queue-item {
        background: rgba(30, 41, 59, 0.52);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(165, 180, 252, 0.2);
        border-radius: 13px;
        padding: 0.78rem 1rem;
        margin-bottom: 0.55rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.5rem;
    }
    .token-badge {
        background: linear-gradient(135deg, #6366f1, #06b6d4);
        color: #ffffff;
        font-weight: 800;
        padding: 0.28rem 0.7rem;
        border-radius: 8px;
        font-size: 0.88rem;
        margin-right: 0.6rem;
        box-shadow: 0 2px 8px rgba(99, 102, 241, 0.4);
    }
    .tag-prio {
        background: rgba(244, 63, 94, 0.24);
        color: #fda4af;
        border: 1px solid rgba(244, 63, 94, 0.5);
        padding: 0.18rem 0.58rem;
        border-radius: 999px;
        font-size: 0.73rem;
        font-weight: 700;
    }
    .tag-grace {
        background: rgba(245, 158, 11, 0.24);
        color: #fde047;
        border: 1px solid rgba(245, 158, 11, 0.5);
        padding: 0.18rem 0.58rem;
        border-radius: 999px;
        font-size: 0.73rem;
        font-weight: 700;
    }
    .tag-norm {
        background: rgba(16, 185, 129, 0.22);
        color: #6ee7b7;
        border: 1px solid rgba(16, 185, 129, 0.45);
        padding: 0.18rem 0.58rem;
        border-radius: 999px;
        font-size: 0.73rem;
        font-weight: 700;
    }
    .wait-pill {
        font-size: 0.8rem;
        color: #cbd5e1;
        font-weight: 500;
    }
    .ticket-pass {
        background: linear-gradient(145deg, rgba(79, 70, 229, 0.45), rgba(6, 182, 212, 0.35));
        backdrop-filter: blur(14px);
        border: 1.5px dashed rgba(125, 211, 252, 0.75);
        border-radius: 16px;
        padding: 1.15rem;
        margin-top: 1rem;
        text-align: center;
        box-shadow: 0 8px 24px rgba(6, 182, 212, 0.25);
    }
    .ticket-pass-num {
        font-size: 2.25rem;
        font-weight: 900;
        color: #ffffff;
        letter-spacing: 0.03em;
        margin: 0.2rem 0;
        text-shadow: 0 2px 12px rgba(56, 189, 248, 0.6);
    }
    .wa-bubble {
        background: linear-gradient(145deg, #065f46, #047857);
        color: #ecfdf5;
        border-left: 4px solid #34d399;
        border-radius: 12px;
        padding: 0.95rem 1.1rem;
        font-size: 0.88rem;
        line-height: 1.45;
        white-space: pre-wrap;
        box-shadow: 0 6px 18px rgba(4, 120, 87, 0.35);
    }
    .section-label {
        font-size: 1.04rem;
        font-weight: 700;
        color: #f1f5f9;
        margin-bottom: 0.7rem;
    }
</style>
""", unsafe_allow_html=True)

DB_FILE = "queue.db"
GRACE_PERIOD_MINS = 5
ADMIN_PIN = "admin123"
LIVE_APP_URL = "https://smart-queue-management-system-anqwzuzgxhfmm2hqq3xssg.streamlit.app"
QR_JOIN_URL = f"{LIVE_APP_URL}/?mode=join"

# --- MULTILINGUAL NOTIFICATION TEMPLATES (META + DLT CATALOG) ---
LANGUAGES = {
    "en": "English",
    "ta": "Tamil (தமிழ்)",
    "hi": "Hindi (हिन्दी)",
    "es": "Spanish (Español)",
    "ar": "Arabic (العربية)"
}

MESSAGE_TEMPLATES = {
    "Now Calling": {
        "en": {
            "tpl_id": "TPL-CALL-EN",
            "meta_name": "curaflow_now_calling_v2",
            "dlt_id": "DLT-TE-10049281",
            "body": "👋 Hello {patient_name}! Your Token *{token_id}* is now called at *{counter_name}* ({practitioner_name}). Please proceed immediately. ⏱ Grace period: 5 mins remaining. Live status: {tracking_url}",
            "btn1": "🏃 I'm On My Way",
            "btn2": "📍 View Live Queue"
        },
        "ta": {
            "tpl_id": "TPL-CALL-TA",
            "meta_name": "curaflow_now_calling_ta",
            "dlt_id": "DLT-TE-10049282",
            "body": "👋 வணக்கம் {patient_name}! உங்கள் டோக்கன் *{token_id}* இப்போது *{counter_name}* ({practitioner_name}) இல் அழைக்கப்படுகிறது. உடனடியாக வரவும். ⏱ சலுகை நேரம்: 5 நிமிடங்கள் உள்ளன. நேரலை: {tracking_url}",
            "btn1": "🏃 நான் வருகிறேன்",
            "btn2": "📍 நேரலை வரிசை"
        },
        "hi": {
            "tpl_id": "TPL-CALL-HI",
            "meta_name": "curaflow_now_calling_hi",
            "dlt_id": "DLT-TE-10049283",
            "body": "👋 नमस्ते {patient_name}! आपका टोकन *{token_id}* अब *{counter_name}* ({practitioner_name}) पर बुलाया गया है। कृपया तुरंत पहुंचे। ⏱ शेष समय: 5 मिनट। लाइव स्थिति: {tracking_url}",
            "btn1": "🏃 मैं आ रहा हूँ",
            "btn2": "📍 लाइव कतार देखें"
        },
        "es": {
            "tpl_id": "TPL-CALL-ES",
            "meta_name": "curaflow_now_calling_es",
            "dlt_id": "DLT-TE-10049284",
            "body": "👋 ¡Hola {patient_name}! Su ficha *{token_id}* ha sido llamada en *{counter_name}* ({practitioner_name}). Por favor acérquese de inmediato. ⏱ Período de gracia: 5 minutos restantes. Enlace: {tracking_url}",
            "btn1": "🏃 Voy en camino",
            "btn2": "📍 Ver Turno en Vivo"
        },
        "ar": {
            "tpl_id": "TPL-CALL-AR",
            "meta_name": "curaflow_now_calling_ar",
            "dlt_id": "DLT-TE-10049285",
            "body": "👋 مرحباً {patient_name}! تم استدعاء رقمك *{token_id}* الآن إلى *{counter_name}* ({practitioner_name}). يرجى التوجه فوراً. ⏱ فترة السماح المتبقية: 5 دقائق. الرابط: {tracking_url}",
            "btn1": "🏃 أنا في طريقي",
            "btn2": "📍 متابعة الطابور مباشر"
        }
    },
    "Proximity Alert (2 Ahead)": {
        "en": {
            "tpl_id": "TPL-PROX-EN",
            "meta_name": "curaflow_proximity_alert_v1",
            "dlt_id": "DLT-TE-10049286",
            "body": "🔔 Almost your turn, {patient_name}! Only 2 visitors ahead of token *{token_id}*. Please make your way toward {counter_name} waiting lounge. Est wait: ~{est_wait} mins.",
            "btn1": "🏃 I'm Heading Over",
            "btn2": "📍 Check Position"
        },
        "ta": {
            "tpl_id": "TPL-PROX-TA",
            "meta_name": "curaflow_proximity_alert_ta",
            "dlt_id": "DLT-TE-10049287",
            "body": "🔔 உங்கள் முறை நெருங்கிவிட்டது, {patient_name}! டோக்கன் *{token_id}*க்கு முன் 2 பேர் மட்டுமே உள்ளனர். தயவுசெய்து {counter_name} காத்திருப்பு பகுதிக்கு வரவும். உத்தேச நேரம்: ~{est_wait} நிமிடங்கள்.",
            "btn1": "🏃 வருகிறேன்",
            "btn2": "📍 நிலையை பார்"
        },
        "hi": {
            "tpl_id": "TPL-PROX-HI",
            "meta_name": "curaflow_proximity_alert_hi",
            "dlt_id": "DLT-TE-10049288",
            "body": "🔔 आपकी बारी निकट है, {patient_name}! टोकन *{token_id}* से आगे केवल 2 व्यक्ति हैं। कृपया {counter_name} प्रतीक्षा क्षेत्र में पहुंचे। अनुमानित प्रतीक्षा: ~{est_wait} मिनट।",
            "btn1": "🏃 मैं जा रहा हूँ",
            "btn2": "📍 स्थिति देखें"
        }
    },
    "Token Issued": {
        "en": {
            "tpl_id": "TPL-ISSUE-EN",
            "meta_name": "curaflow_token_issued_v1",
            "dlt_id": "DLT-TE-10049289",
            "body": "✅ Check-in confirmed! Welcome to CuraFlow, {patient_name}. Your token is *{token_id}*. Estimated wait: ~{est_wait} mins at {counter_name}. Live status: {tracking_url}",
            "btn1": "📍 View Live Tracker",
            "btn2": "❌ Cancel Ticket"
        }
    },
    "Grace Period Warning": {
        "en": {
            "tpl_id": "TPL-GRACE-EN",
            "meta_name": "curaflow_grace_warning_v1",
            "dlt_id": "DLT-TE-10049290",
            "body": "⚠️ Urgent: Final call for Token *{token_id}* ({patient_name}) at {counter_name}. Grace period active before auto-demote. Tap below if in transit.",
            "btn1": "⏱ Request +2 Mins",
            "btn2": "🏃 Arrived at Door"
        }
    },
    "No-Show Alert": {
        "en": {
            "tpl_id": "TPL-SKIP-EN",
            "meta_name": "curaflow_noshow_reassign_v1",
            "dlt_id": "DLT-TE-10049291",
            "body": "❌ Token *{token_id}* was marked as absent after grace expiry. Tap below within 10 mins to reactivate your queue spot without re-entering details.",
            "btn1": "🔄 Reactivate Token",
            "btn2": "💬 Contact Desk"
        }
    }
}

# --- UNIVERSAL SECTOR PRESETS (COMMON FOR ALL QUEUES BY DEFAULT) ---
DEFAULT_SECTOR = "🌐 Universal Queue (All Sectors)"

SECTOR_CONFIGS = {
    "🌐 Universal Queue (All Sectors)": {
        "prefix": "Q-",
        "entity_label": "Visitor",
        "counters": ["Counter 1", "Counter 2", "Counter 3"],
        "practitioner": "Service Desk",
        "priority_label": "Priority / VIP / Emergency",
        "normal_label": "Standard Queue",
        "default_mins": 3.0,
        "banner": "All-in-One Virtual Queue for Clinics, Events, Canteens, Offices & Salons"
    },
    "🏥 Clinic & Diagnostic Lab": {
        "prefix": "P-",
        "entity_label": "Patient",
        "counters": ["Doctor Room 1", "Sample Collection", "Pharmacy"],
        "practitioner": "Duty Specialist",
        "priority_label": "Emergency / Senior Citizen",
        "normal_label": "Regular Checkup",
        "default_mins": 5.0,
        "banner": "Hospital & Lab Virtual OPD Token Desk"
    },
    "🎓 College Event / Canteen": {
        "prefix": "E-",
        "entity_label": "Participant",
        "counters": ["Desk 1", "Desk 2", "Express Counter"],
        "practitioner": "Event Coordinator",
        "priority_label": "VIP / Fast-Track",
        "normal_label": "General",
        "default_mins": 2.0,
        "banner": "Campus Symposium, Hackathon & Canteen Express Queue"
    },
    "🏢 E-Sevai / Bank / Service Centre": {
        "prefix": "S-",
        "entity_label": "Applicant",
        "counters": ["Window 1 (Docs)", "Window 2 (Payment)", "Window 3 (Support)"],
        "practitioner": "Service Officer",
        "priority_label": "Senior Citizen / Priority",
        "normal_label": "Standard Service",
        "default_mins": 4.0,
        "banner": "Public Service & Citizen Token Management Portal"
    }
}

# --- DATABASE SETUP & MIGRATION ---
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    c.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('active_sector', ?)", (DEFAULT_SECTOR,))

    c.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            token INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            lang TEXT DEFAULT 'en',
            category TEXT NOT NULL,
            is_priority INTEGER DEFAULT 0,
            sector TEXT,
            status TEXT NOT NULL,
            counter TEXT,
            joined_at TEXT NOT NULL,
            called_at TEXT,
            completed_at TEXT,
            service_duration_mins REAL,
            reinstated INTEGER DEFAULT 0
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS dispatch_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            token_code TEXT NOT NULL,
            recipient TEXT NOT NULL,
            channel TEXT NOT NULL,
            lang TEXT NOT NULL,
            milestone TEXT NOT NULL,
            template_id TEXT NOT NULL,
            status TEXT NOT NULL,
            message_preview TEXT,
            dispatched_at TEXT NOT NULL
        )
    """)

    c.execute("PRAGMA table_info(tickets)")
    existing_cols = [col[1] for col in c.fetchall()]
    migrations = {
        "phone": "TEXT",
        "lang": "TEXT DEFAULT 'en'",
        "is_priority": "INTEGER DEFAULT 0",
        "sector": "TEXT",
        "counter": "TEXT",
        "called_at": "TEXT",
        "service_duration_mins": "REAL",
        "reinstated": "INTEGER DEFAULT 0"
    }
    for col_name, col_type in migrations.items():
        if col_name not in existing_cols:
            c.execute(f"ALTER TABLE tickets ADD COLUMN {col_name} {col_type}")

    c.execute("SELECT COUNT(*) FROM tickets")
    if c.fetchone()[0] == 0:
        c.execute("INSERT INTO sqlite_sequence (name, seq) VALUES ('tickets', 100)")
    conn.commit()
    conn.close()

def render_template_message(milestone, lang_code, vars_dict):
    milestone_map = MESSAGE_TEMPLATES.get(milestone, MESSAGE_TEMPLATES["Now Calling"])
    tpl = milestone_map.get(lang_code, milestone_map.get("en"))
    text = tpl["body"].format(**vars_dict)
    return text, tpl["tpl_id"], tpl["meta_name"], tpl["dlt_id"], tpl["btn1"], tpl["btn2"]

def log_dispatch(token_code, recipient, channel, lang_code, milestone, template_id, status, preview):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    ts = datetime.now().strftime("%I:%M:%S %p")
    c.execute(
        """INSERT INTO dispatch_logs
           (token_code, recipient, channel, lang, milestone, template_id, status, message_preview, dispatched_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (token_code, recipient, channel, lang_code, milestone, template_id, status, preview, ts)
    )
    conn.commit()
    conn.close()

def get_active_sector():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT value FROM settings WHERE key = 'active_sector'")
    row = c.fetchone()
    conn.close()
    return row[0] if (row and row[0] in SECTOR_CONFIGS) else DEFAULT_SECTOR

def set_active_sector(sector_name):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("UPDATE settings SET value = ? WHERE key = 'active_sector'", (sector_name,))
    conn.commit()
    conn.close()

def get_smart_avg_service_time(baseline_mins):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        SELECT service_duration_mins FROM tickets
        WHERE status = 'completed' AND service_duration_mins IS NOT NULL AND service_duration_mins > 0.2
        ORDER BY token DESC LIMIT 15
    """)
    durations = [row[0] for row in c.fetchall()]
    conn.close()
    if not durations:
        return baseline_mins, False
    rolling_avg = sum(durations) / len(durations)
    smart_avg = round((0.7 * rolling_avg) + (0.3 * baseline_mins), 1)
    return max(1.0, smart_avg), True

def add_ticket(name, phone, lang_code, category_label, is_priority_flag, sector_name, prefix, first_counter, est_wait):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    joined_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute(
        """INSERT INTO tickets (name, phone, lang, category, is_priority, sector, status, joined_at, reinstated)
           VALUES (?, ?, ?, ?, ?, ?, 'waiting', ?, 0)""",
        (name, phone, lang_code, category_label, is_priority_flag, sector_name, joined_at)
    )
    token_id = c.lastrowid
    conn.commit()
    conn.close()

    token_code = f"{prefix}{token_id}"
    msg_text, tpl_id, _, _, _, _ = render_template_message(
        "Token Issued",
        lang_code,
        {
            "patient_name": name,
            "token_id": token_code,
            "counter_name": first_counter,
            "est_wait": est_wait,
            "tracking_url": LIVE_APP_URL
        }
    )
    recipient_display = f"{name} ({phone})" if phone else f"{name} (Web Pass)"
    channel = "WhatsApp" if phone else "In-App Pass"
    log_dispatch(token_code, recipient_display, channel, lang_code, "Token Issued", tpl_id, "Delivered", msg_text)
    return token_id, msg_text

def get_waiting_queue():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        SELECT token, name, phone, lang, category, is_priority, joined_at, reinstated
        FROM tickets
        WHERE status = 'waiting'
        ORDER BY
            CASE
                WHEN is_priority = 1 THEN 0
                WHEN reinstated = 1 THEN 1
                ELSE 2
            END,
            token ASC
    """)
    rows = c.fetchall()
    conn.close()
    return rows

def get_grace_hold_tickets():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT token, name, phone, lang, category, called_at, counter FROM tickets WHERE status = 'grace_hold' ORDER BY token ASC")
    rows = c.fetchall()
    conn.close()
    return rows

def get_active_counters():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT counter, token, name, phone, lang, category, is_priority, called_at FROM tickets WHERE status = 'serving'")
    rows = c.fetchall()
    conn.close()
    return {row[0]: (row[1], row[2], row[3], row[4], row[5], row[6], row[7]) for row in rows}

def get_stats():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM tickets WHERE status = 'completed'")
    served = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM tickets WHERE status = 'skipped'")
    skipped = c.fetchone()[0]
    conn.close()
    return served, skipped

def advance_queue_for_counter(counter_name, prefix, practitioner, smart_avg_mins, num_counters, action="completed"):
    conn = sqlite3.connect(DB_FILE, timeout=15)
    c = conn.cursor()
    now_dt = datetime.now()
    now_str = now_dt.strftime("%Y-%m-%d %H:%M:%S")
    pending_logs = []

    c.execute("SELECT token, name, phone, lang, called_at FROM tickets WHERE status = 'serving' AND counter = ?", (counter_name,))
    curr = c.fetchone()
    if curr:
        curr_token, curr_name, curr_phone, curr_lang, called_at_str = curr
        curr_code = f"{prefix}{curr_token}"
        duration_mins = None
        if action == "completed" and called_at_str:
            try:
                called_dt = datetime.strptime(called_at_str, "%Y-%m-%d %H:%M:%S")
                duration_mins = round((now_dt - called_dt).total_seconds() / 60.0, 2)
            except ValueError:
                duration_mins = None

        c.execute(
            "UPDATE tickets SET status = ?, completed_at = ?, service_duration_mins = ? WHERE token = ?",
            (action, now_str, duration_mins, curr_token)
        )

        if action == "grace_hold":
            msg, tpl_id, _, _, _, _ = render_template_message(
                "Grace Period Warning", curr_lang or "en",
                {"patient_name": curr_name, "token_id": curr_code, "counter_name": counter_name}
            )
            pending_logs.append((curr_code, f"{curr_name} ({curr_phone or 'Web'})", "WhatsApp + SMS", curr_lang or "en", "Grace Period Warning", tpl_id, "Sent", msg))
        elif action == "skipped":
            msg, tpl_id, _, _, _, _ = render_template_message(
                "No-Show Alert", curr_lang or "en",
                {"patient_name": curr_name, "token_id": curr_code}
            )
            pending_logs.append((curr_code, f"{curr_name} ({curr_phone or 'Web'})", "WhatsApp", curr_lang or "en", "No-Show Alert", tpl_id, "Sent", msg))

    c.execute("""
        SELECT token, name, phone, lang FROM tickets
        WHERE status = 'waiting'
        ORDER BY
            CASE
                WHEN is_priority = 1 THEN 0
                WHEN reinstated = 1 THEN 1
                ELSE 2
            END,
            token ASC
        LIMIT 1
    """)
    next_row = c.fetchone()
    called_ticket = None
    if next_row:
        nxt_tok, nxt_name, nxt_phone, nxt_lang = next_row
        nxt_code = f"{prefix}{nxt_tok}"
        c.execute(
            "UPDATE tickets SET status = 'serving', counter = ?, called_at = ? WHERE token = ?",
            (counter_name, now_str, nxt_tok)
        )
        called_ticket = (nxt_tok, nxt_name, counter_name)

        call_msg, call_tpl, _, _, _, _ = render_template_message(
            "Now Calling", nxt_lang or "en",
            {
                "patient_name": nxt_name,
                "token_id": nxt_code,
                "counter_name": counter_name,
                "practitioner_name": practitioner,
                "tracking_url": LIVE_APP_URL
            }
        )
        ch = "WhatsApp" if nxt_phone else "Live Display"
        pending_logs.append((nxt_code, f"{nxt_name} ({nxt_phone or 'Web'})", ch, nxt_lang or "en", f"Now Calling ({counter_name})", call_tpl, "Delivered", call_msg))

    c.execute("""
        SELECT token, name, phone, lang FROM tickets
        WHERE status = 'waiting'
        ORDER BY
            CASE
                WHEN is_priority = 1 THEN 0
                WHEN reinstated = 1 THEN 1
                ELSE 2
            END,
            token ASC
        LIMIT 3
    """)
    upcoming = c.fetchall()
    conn.commit()
    conn.close()

    if len(upcoming) == 3:
        p_tok, p_name, p_phone, p_lang = upcoming[2]
        p_code = f"{prefix}{p_tok}"
        est_w = max(1, round((2 * smart_avg_mins) / num_counters))
        prox_msg, prox_tpl, _, _, _, _ = render_template_message(
            "Proximity Alert (2 Ahead)", p_lang or "en",
            {"patient_name": p_name, "token_id": p_code, "counter_name": counter_name, "est_wait": est_w}
        )
        pending_logs.append((p_code, f"{p_name} ({p_phone or 'Web'})", "WhatsApp", p_lang or "en", "Proximity Alert (2 Ahead)", prox_tpl, "Auto-Triggered", prox_msg))

    for log_entry in pending_logs:
        log_dispatch(*log_entry)

    return called_ticket

def reinstate_grace_ticket(token_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("UPDATE tickets SET status = 'waiting', reinstated = 1, counter = NULL WHERE token = ? AND status = 'grace_hold'", (token_id,))
    conn.commit()
    conn.close()

def expire_grace_ticket(token_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("UPDATE tickets SET status = 'skipped', completed_at = ? WHERE token = ?", (now_str, token_id))
    conn.commit()
    conn.close()

def get_dispatch_logs_df():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT token_code AS 'Token ID', recipient AS 'Recipient', channel AS 'Channel', lang AS 'Lang', milestone AS 'Milestone', template_id AS 'Template', status AS 'Status', dispatched_at AS 'Timestamp' FROM dispatch_logs ORDER BY id DESC LIMIT 25", conn)
    conn.close()
    return df

def get_all_tickets_df():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT * FROM tickets ORDER BY token DESC", conn)
    conn.close()
    return df

def reset_all_data():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("DELETE FROM tickets")
    c.execute("DELETE FROM dispatch_logs")
    c.execute("UPDATE sqlite_sequence SET seq = 100 WHERE name = 'tickets'")
    conn.commit()
    conn.close()

def generate_qr(data):
    qr = qrcode.QRCode(box_size=8, border=2)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0f172a", back_color="white")
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

def speak_announcement(prefix, token, name, counter_name):
    spoken_code = f"{prefix.replace('-', ' ')} {token}"
    text = f"Token {spoken_code}, {name}, please proceed to {counter_name}."
    components.html(
        f"""
        <script>
            if ('speechSynthesis' in window) {{
                window.speechSynthesis.cancel();
                const msg = new SpeechSynthesisUtterance("{text}");
                msg.rate = 0.95;
                window.speechSynthesis.speak(msg);
            }}
        </script>
        """,
        height=0
    )

def format_time_short(ts_str):
    if not ts_str:
        return "-"
    try:
        return datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S").strftime("%I:%M %p")
    except ValueError:
        return ts_str

def elapsed_mins_since(ts_str):
    if not ts_str:
        return 0.0
    try:
        dt = datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S")
        return round((datetime.now() - dt).total_seconds() / 60.0, 1)
    except ValueError:
        return 0.0

init_db()
active_sector = get_active_sector()
cfg = SECTOR_CONFIGS[active_sector]
prefix = cfg["prefix"]
counters = cfg["counters"]

# --- VOICE ANNOUNCEMENT TRIGGER ---
if "announce_ticket" in st.session_state and st.session_state.announce_ticket:
    t_num, t_name, t_counter = st.session_state.announce_ticket
    speak_announcement(prefix, t_num, t_name, t_counter)
    st.session_state.announce_ticket = None

# --- SIDEBAR ---
with st.sidebar:
    st.markdown("### 🎫 CuraFlow Hub")
    role = st.radio("Mode", ["👤 Customer Portal", "🔐 Staff Admin"], label_visibility="collapsed")
    st.divider()
    st.caption("Quick Sector Switch:")
    quick_sector = st.selectbox(
        "Domain",
        list(SECTOR_CONFIGS.keys()),
        index=list(SECTOR_CONFIGS.keys()).index(active_sector),
        label_visibility="collapsed"
    )
    if quick_sector != active_sector:
        set_active_sector(quick_sector)
        st.rerun()

    st.divider()
    if role == "👤 Customer Portal":
        auto_refresh = st.toggle("🔄 Smooth Live Sync (6s)", value=True)
    else:
        auto_refresh = False

# --- HERO BANNER ---
domain_title = active_sector.split(" ", 1)[1]
pill_text = "📱 QR Express Check-In" if is_qr_join_mode else "✨ Universal Multi-Sector Live Hub"
st.markdown(f"""
<div class="hero-banner">
    <div>
        <h1 class="hero-title">🎫 CuraFlow — {domain_title}</h1>
        <p class="hero-sub">{cfg['banner']}</p>
    </div>
    <div><span class="hero-pill">{pill_text}</span></div>
</div>
""", unsafe_allow_html=True)

# --- SMOOTH FRAGMENT FOR LIVE COUNTERS & KPIs (NO PAGE FLASH) ---
@st.fragment(run_every=6 if (role == "👤 Customer Portal" and auto_refresh) else None)
def render_live_scoreboard():
    active_counters = get_active_counters()
    waiting_list = get_waiting_queue()
    grace_list = get_grace_hold_tickets()
    served_count, skipped_count = get_stats()
    smart_avg_mins, is_adaptive = get_smart_avg_service_time(cfg["default_mins"])

    st.markdown('<div class="section-label">📢 Now Serving</div>', unsafe_allow_html=True)
    c_cols = st.columns(len(counters))
    for idx, cname in enumerate(counters):
        with c_cols[idx]:
            if cname in active_counters:
                tok, pname, pphone, plang, pcat, is_prio, called_ts = active_counters[cname]
                tag_cls = "tag-prio" if is_prio == 1 else "tag-norm"
                st.markdown(f"""
                <div class="counter-card active">
                    <div class="counter-name">{cname}</div>
                    <div class="counter-token">{prefix}{tok} • {pname}</div>
                    <div class="counter-meta"><span class="{tag_cls}">{pcat}</span>  •  {format_time_short(called_ts)}</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="counter-card idle">
                    <div class="counter-name">{cname}</div>
                    <div class="counter-token">Available</div>
                    <div class="counter-meta">Ready for next {cfg['entity_label'].lower()}</div>
                </div>
                """, unsafe_allow_html=True)

    st.write("")

    est_total_wait = round((len(waiting_list) * smart_avg_mins) / len(counters))
    pace_label = f"Adaptive ({smart_avg_mins}m/turn)" if is_adaptive else f"Est. ({smart_avg_mins}m/turn)"

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f"""
        <div class="kpi-card kpi-blue">
            <div class="kpi-label">Waiting</div>
            <div class="kpi-val">{len(waiting_list)}</div>
            <div class="kpi-sub">{cfg['entity_label']}s in queue</div>
        </div>""", unsafe_allow_html=True)
    with k2:
        st.markdown(f"""
        <div class="kpi-card kpi-purple">
            <div class="kpi-label">Smart Wait</div>
            <div class="kpi-val">~{est_total_wait} min</div>
            <div class="kpi-sub">{pace_label}</div>
        </div>""", unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
        <div class="kpi-card kpi-amber">
            <div class="kpi-label">Grace Hold</div>
            <div class="kpi-val">{len(grace_list)}</div>
            <div class="kpi-sub">{GRACE_PERIOD_MINS}-min reclaim window</div>
        </div>""", unsafe_allow_html=True)
    with k4:
        st.markdown(f"""
        <div class="kpi-card kpi-emerald">
            <div class="kpi-label">Completed</div>
            <div class="kpi-val">{served_count}</div>
            <div class="kpi-sub">{skipped_count} skipped today</div>
        </div>""", unsafe_allow_html=True)

render_live_scoreboard()
st.divider()

# ==========================================
# VIEW 1: CUSTOMER PORTAL
# ==========================================
if role == "👤 Customer Portal":
    left_col, right_col = st.columns([1, 1.35], gap="large")

    with left_col:
        st.markdown(f'<div class="section-label">🎟️ Get Your {cfg["entity_label"]} Token</div>', unsafe_allow_html=True)
        with st.form("join_queue_form", clear_on_submit=True):
            user_name = st.text_input(f"{cfg['entity_label']} Name", placeholder="Enter your full name")
            c_sub1, c_sub2 = st.columns(2)
            with c_sub1:
                user_phone = st.text_input("WhatsApp / SMS (Optional)", placeholder="+91 98765 43210")
            with c_sub2:
                lang_choice = st.selectbox("Alert Language", list(LANGUAGES.keys()), format_func=lambda k: LANGUAGES[k])
            cat_choice = st.selectbox("Category", [cfg["normal_label"], cfg["priority_label"]])
            submitted = st.form_submit_button("Generate Token & Alerts", type="primary", use_container_width=True)

            if submitted:
                if not user_name.strip():
                    st.error("Please enter your name to continue.")
                else:
                    is_prio = 1 if cat_choice == cfg["priority_label"] else 0
                    curr_waiting = get_waiting_queue()
                    smart_avg_mins, _ = get_smart_avg_service_time(cfg["default_mins"])
                    next_wait = max(1, round(((len(curr_waiting) + 1) * smart_avg_mins) / len(counters)))
                    new_token, issued_msg = add_ticket(
                        user_name.strip(), user_phone.strip(), lang_choice,
                        cat_choice, is_prio, active_sector, prefix, counters[0], next_wait
                    )
                    st.session_state.last_ticket = (new_token, user_name.strip(), user_phone.strip(), cat_choice, prefix, issued_msg)
                    st.rerun()

        if "last_ticket" in st.session_state:
            t_num, t_name, t_phone, t_cat, t_pref, t_msg = st.session_state.last_ticket
            st.markdown(f"""
            <div class="ticket-pass">
                <div style="font-size:0.74rem; color:#e0e7ff; text-transform:uppercase; letter-spacing:0.08em;">CuraFlow Digital Pass</div>
                <div class="ticket-pass-num">{t_pref}{t_num}</div>
                <div style="font-size:1rem; font-weight:700; color:#ffffff;">{t_name}</div>
                <div style="font-size:0.8rem; color:#bae6fd; margin-top:0.2rem;">{t_cat}</div>
            </div>
            """, unsafe_allow_html=True)
            qr_col1, qr_col2, qr_col3 = st.columns([1, 1.1, 1])
            with qr_col2:
                st.write("")
                st.image(generate_qr(f"Token {t_pref}{t_num} | {t_name} | {t_cat}"), use_container_width=True)

            clean_digits = "".join(ch for ch in t_phone if ch.isdigit())
            wa_link = f"https://wa.me/{clean_digits}?text={quote(t_msg)}" if clean_digits else f"https://wa.me/?text={quote(t_msg)}"
            st.link_button("📲 Save Digital Pass on WhatsApp", wa_link, use_container_width=True)

    with right_col:
        @st.fragment(run_every=6 if auto_refresh else None)
        def render_customer_waiting_list():
            waiting_list = get_waiting_queue()
            grace_list = get_grace_hold_tickets()
            smart_avg_mins, _ = get_smart_avg_service_time(cfg["default_mins"])

            st.markdown('<div class="section-label">⏳ Up Next in Queue</div>', unsafe_allow_html=True)
            if not waiting_list:
                st.info("Queue is clear — walk straight up to any available counter!")
            else:
                for idx, (token, name, phone, lang_c, category, is_prio, joined_at, reinstated) in enumerate(waiting_list):
                    wait_mins = round(((idx + 1) * smart_avg_mins) / len(counters))
                    if is_prio == 1:
                        badge_html = f'<span class="tag-prio">{category}</span>'
                    elif reinstated == 1:
                        badge_html = '<span class="tag-grace">Grace Reclaimed</span>'
                    else:
                        badge_html = f'<span class="tag-norm">{category}</span>'

                    prox_tag = '  <span class="tag-grace">🔔 Next Up</span>' if idx < 2 else ""
                    st.markdown(f"""
                    <div class="queue-item">
                        <div>
                            <span class="token-badge">{prefix}{token}</span>
                            <strong style="color:#ffffff; font-size:0.96rem;">{name}</strong>
                              {badge_html}{prox_tag}
                        </div>
                        <div class="wait-pill">~{wait_mins} min wait  •  {lang_c.upper()}  •  {format_time_short(joined_at)}</div>
                    </div>
                    """, unsafe_allow_html=True)

            if grace_list:
                st.write("")
                st.warning(f"⏳ **Grace-Period Hold ({GRACE_PERIOD_MINS} mins):**")
                for g_tok, g_name, _, _, _, g_called, _ in grace_list:
                    mins_passed = elapsed_mins_since(g_called)
                    remaining = max(0.0, round(GRACE_PERIOD_MINS - mins_passed, 1))
                    st.caption(f"• **{prefix}{g_tok}** ({g_name}) — {remaining}m left to reclaim at desk")

        render_customer_waiting_list()

# ==========================================
# VIEW 2: STAFF ADMIN PANEL
# ==========================================
else:
    if "admin_authenticated" not in st.session_state:
        st.session_state.admin_authenticated = False

    if not st.session_state.admin_authenticated:
        _, login_box, _ = st.columns([1, 1.2, 1])
        with login_box:
            st.markdown('<div class="section-label">🔐 Staff Access</div>', unsafe_allow_html=True)
            with st.form("admin_login_form"):
                entered_pin = st.text_input("Enter Admin PIN", type="password", placeholder="••••••")
                login_btn = st.form_submit_button("Unlock Workspace", type="primary", use_container_width=True)
                if login_btn:
                    if entered_pin == ADMIN_PIN:
                        st.session_state.admin_authenticated = True
                        st.rerun()
                    else:
                        st.error("Invalid PIN.")
            st.caption("Default demo PIN: `admin123`")

    else:
        active_counters = get_active_counters()
        waiting_list = get_waiting_queue()
        grace_list = get_grace_hold_tickets()
        smart_avg_mins, _ = get_smart_avg_service_time(cfg["default_mins"])

        top1, top2, top3 = st.columns([2.2, 1.5, 0.8])
        with top1:
            selected_counter = st.selectbox("Operating Station", counters, label_visibility="collapsed")
        with top2:
            voice_enabled = st.toggle("🔊 Voice Callout", value=True)
        with top3:
            if st.button("Lock 🔒", use_container_width=True):
                st.session_state.admin_authenticated = False
                st.rerun()

        b1, b2, b3, b4 = st.columns([1.4, 1.2, 1.1, 0.7])
        with b1:
            if st.button(f"Call Next → {selected_counter}", type="primary", use_container_width=True):
                called = advance_queue_for_counter(
                    selected_counter, prefix, cfg["practitioner"], smart_avg_mins, len(counters), "completed"
                )
                if called and voice_enabled:
                    st.session_state.announce_ticket = called
                st.rerun()
        with b2:
            if st.button("Grace Hold ⏳", use_container_width=True):
                called = advance_queue_for_counter(
                    selected_counter, prefix, cfg["practitioner"], smart_avg_mins, len(counters), "grace_hold"
                )
                if called and voice_enabled:
                    st.session_state.announce_ticket = called
                st.rerun()
        with b3:
            if st.button("No-Show ⏭️", use_container_width=True):
                called = advance_queue_for_counter(
                    selected_counter, prefix, cfg["practitioner"], smart_avg_mins, len(counters), "skipped"
                )
                if called and voice_enabled:
                    st.session_state.announce_ticket = called
                st.rerun()
        with b4:
            if st.button("Reset 🔄", use_container_width=True):
                reset_all_data()
                st.rerun()

        if selected_counter in active_counters:
            s_tok, s_name, s_phone, s_lang, s_cat, _, _ = active_counters[selected_counter]
            s_code = f"{prefix}{s_tok}"
            wa_msg, _, _, _, _, _ = render_template_message(
                "Now Calling", s_lang or "en",
                {
                    "patient_name": s_name,
                    "token_id": s_code,
                    "counter_name": selected_counter,
                    "practitioner_name": cfg["practitioner"],
                    "tracking_url": LIVE_APP_URL
                }
            )
            digits = "".join(ch for ch in (s_phone or "") if ch.isdigit())
            wa_url = f"https://wa.me/{digits}?text={quote(wa_msg)}" if digits else f"https://wa.me/?text={quote(wa_msg)}"
            st.link_button(f"📲 Send Live WhatsApp Alert to {s_name} ({s_code})", wa_url)

        st.write("")
        tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
            f"⏳ Queue ({len(waiting_list)})",
            f"🟡 Grace Hold ({len(grace_list)})",
            "💬 Messaging & Templates",
            "🖨️ Entrance QR",
            "📊 Analytics",
            "🌐 Sector Mode"
        ])

        with tab1:
            if not waiting_list:
                st.info("No visitors waiting.")
            else:
                for idx, (token, name, phone, lang_c, category, is_prio, joined_at, reinstated) in enumerate(waiting_list):
                    if is_prio == 1:
                        badge_html = f'<span class="tag-prio">{category}</span>'
                    elif reinstated == 1:
                        badge_html = '<span class="tag-grace">Grace Reclaimed</span>'
                    else:
                        badge_html = f'<span class="tag-norm">{category}</span>'

                    st.markdown(f"""
                    <div class="queue-item">
                        <div>
                            <span class="token-badge">{prefix}{token}</span>
                            <strong style="color:#ffffff;">{name}</strong>
                              {badge_html}
                        </div>
                        <div class="wait-pill">{phone or 'No phone'}  •  {lang_c.upper()}  •  {format_time_short(joined_at)}</div>
                    </div>
                    """, unsafe_allow_html=True)

        with tab2:
            st.caption(f"Visitors marked late have **{GRACE_PERIOD_MINS} minutes** to reclaim their spot.")
            if not grace_list:
                st.info("No tokens on grace hold.")
            else:
                for g_tok, g_name, g_phone, g_lang, g_cat, g_called, g_counter in grace_list:
                    mins_passed = elapsed_mins_since(g_called)
                    expired = mins_passed > GRACE_PERIOD_MINS
                    status_tag = f"Expired ({mins_passed}m ago)" if expired else f"{round(GRACE_PERIOD_MINS - mins_passed, 1)}m remaining"

                    gc1, gc2, gc3 = st.columns([2.6, 1, 1])
                    gc1.markdown(f"**{prefix}{g_tok}** — {g_name} ({g_counter}) • *{status_tag}*")
                    if gc2.button("Reclaim ✅", key=f"reclaim_{g_tok}", use_container_width=True):
                        reinstate_grace_ticket(g_tok)
                        st.rerun()
                    if gc3.button("Drop ❌", key=f"drop_{g_tok}", use_container_width=True):
                        expire_grace_ticket(g_tok)
                        st.rerun()

        with tab3:
            st.markdown("#### 📱 Template Studio & Live Device Preview")
            t_col1, t_col2 = st.columns([1.2, 1], gap="large")
            with t_col1:
                sel_milestone = st.selectbox("Milestone Event", list(MESSAGE_TEMPLATES.keys()))
                avail_langs = list(MESSAGE_TEMPLATES[sel_milestone].keys())
                sel_lang = st.radio(
                    "Language",
                    avail_langs,
                    format_func=lambda k: LANGUAGES[k],
                    horizontal=True
                )
                sample_vars = {
                    "patient_name": "Sriram M",
                    "token_id": f"{prefix}101",
                    "counter_name": selected_counter,
                    "practitioner_name": cfg["practitioner"],
                    "est_wait": "6",
                    "tracking_url": LIVE_APP_URL
                }
                rendered_msg, tpl_id, meta_name, dlt_id, b1_txt, b2_txt = render_template_message(
                    sel_milestone, sel_lang, sample_vars
                )
                st.caption(f"**Template ID:** `{tpl_id}` • **Meta:** `{meta_name}` • **DLT:** `{dlt_id}`")
                st.text_area("Rendered Payload", value=rendered_msg, height=130, disabled=True)

            with t_col2:
                st.markdown("**WhatsApp Device Simulator**")
                st.markdown(f"""
                <div class="wa-bubble">
                    <div style="font-size:0.72rem; color:#6ee7b7; font-weight:700; margin-bottom:0.35rem;">✓ CuraFlow Official Business</div>
                    {rendered_msg}
                    <div style="margin-top:0.75rem; padding-top:0.5rem; border-top:1px solid rgba(255,255,255,0.15); font-size:0.8rem; color:#a7f3d0;">
                        <strong>[ {b1_txt} ]</strong>    <strong>[ {b2_txt} ]</strong>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            st.divider()
            st.markdown("#### 📡 Real-Time Dispatch Ledger")
            ledger_df = get_dispatch_logs_df()
            if ledger_df.empty:
                st.info("No alerts dispatched yet. Generate a token or call next to see live logs.")
            else:
                st.dataframe(ledger_df, use_container_width=True, hide_index=True)

        with tab4:
            qr_c1, qr_c2 = st.columns([1, 2])
            qr_bytes = generate_qr(QR_JOIN_URL)
            with qr_c1:
                st.image(qr_bytes, width=210)
            with qr_c2:
                st.markdown("#### Zero-Hardware Entrance QR")
                st.write("Display this QR at your entrance. Scanning opens the mobile Express Check-In screen directly.")
                st.code(QR_JOIN_URL, language=None)
                st.download_button(
                    label="⬇️ Download QR Poster (PNG)",
                    data=qr_bytes,
                    file_name="queue_entrance_qr.png",
                    mime="image/png"
                )

        with tab5:
            df_all = get_all_tickets_df()
            if df_all.empty:
                st.info("No records available yet.")
            else:
                ch1, ch2 = st.columns(2)
                with ch1:
                    st.caption("By Category")
                    st.bar_chart(df_all["category"].value_counts())
                with ch2:
                    st.caption("By Status")
                    st.bar_chart(df_all["status"].value_counts())

                st.dataframe(df_all, use_container_width=True, hide_index=True)
                csv_data = df_all.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="📥 Export CSV Report",
                    data=csv_data,
                    file_name=f"queue_report_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )

        with tab6:
            st.markdown("#### Switch Active Queue Domain")
            st.caption("Instantly adapts token prefixes, counter names, and priority labels for any organization:")
            s1, s2 = st.columns([2.5, 1])
            with s1:
                chosen_sector = st.selectbox(
                    "Domain",
                    list(SECTOR_CONFIGS.keys()),
                    index=list(SECTOR_CONFIGS.keys()).index(active_sector),
                    label_visibility="collapsed"
                )
            with s2:
                if st.button("Switch Domain ✅", type="primary", use_container_width=True):
                    set_active_sector(chosen_sector)
                    st.rerun()
