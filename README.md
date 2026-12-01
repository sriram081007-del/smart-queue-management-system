# 🎫 Smart Queue Management System

A real-time virtual queue and digital token management web application built with **Python**, **Streamlit**, and **SQLite**.

## ✨ Key Features
- **Virtual Token Generation:** Instant token creation with unique **QR Code** passes.
- **Priority Queue Scheduling:** Emergency/Priority tokens automatically jump ahead of normal tokens while maintaining FIFO order within each tier.
- **Dynamic Wait-Time Estimation:** Calculates real-time waiting duration based on active queue length.
- **Persistent SQLite Storage:** Preserves queue state, served counts, and skipped token history across sessions.
- **Counter Admin Panel:** One-click controls to call next token, skip no-shows, and view historical logs.

## 🛠️ Tech Stack
- **Frontend / UI:** Streamlit
- **Backend & Logic:** Python 3.12
- **Database:** SQLite3
- **Utilities:** `qrcode`, `pillow`

## 🚀 Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py