# 🎫 CuraFlow — Universal Smart Queue Management System

A real-time, multi-sector virtual queue and digital token platform built with **Python**, **Streamlit**, **SQLite**, and **Pandas**. Designed to replace physical waiting lines across clinics, campus events, canteens, E-Sevai centres, and service desks without dedicated kiosk hardware.

🔗 **Live Demo:** [https://smart-queue-management-system-anqwzuzgxhfmm2hqq3xssg.streamlit.app](https://smart-queue-management-system-anqwzuzgxhfmm2hqq3xssg.streamlit.app)

## ✨ Key Features
- **Universal & Multi-Sector Presets:** Starts in a common **Universal Queue (`Q-`)** mode with instant switching across **Clinic & Diagnostic Lab (`P-`)**, **College Event / Canteen (`E-`)**, and **E-Sevai / Service Centre (`S-`)**.
- **Zero-Hardware QR Check-In (`?mode=join`):** Visitors scan an entrance QR code to open a mobile express check-in screen and receive a digital QR boarding pass.
- **Flicker-Free Live Sync:** Uses `@st.fragment` background updates so live counter boards and wait queues refresh without full-page reloads.
- **Priority & 5-Minute Grace-Period Logic:** Prioritizes emergency/VIP tokens while preserving FIFO order, with a 5-minute grace-period hold to reinstate late arrivals.
- **Adaptive Smart Wait-Time Prediction:** Computes rolling average service durations from completed tickets across multiple counters.
- **Multilingual Notification Studio & Dispatch Ledger:** Renders WhatsApp & DLT-compliant alert templates across 5 languages (English, Tamil, Hindi, Spanish, Arabic) with one-click WhatsApp pass sharing and live dispatch logs.
- **Voice Callouts & Analytics:** Browser Web Speech API token announcements, category/status charts, and CSV report export.

## 🛠️ Tech Stack
- **Frontend & UI:** Streamlit, Custom Aurora Glassmorphism CSS, Web Speech API
- **Backend & Database:** Python, SQLite3
- **Data & Utilities:** Pandas, `qrcode`, Pillow
