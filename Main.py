from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import datetime
import os  # <-- Dynamic folder check karne ke liye add kiya hai

app = FastAPI()

# Allow your dashboard (HTML) to talk to this server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# SQLite Database Setup
def init_db():
    # 📁 Agar audio folder server par nahi milega, toh yeh line use khud bana degi
    if not os.path.exists("audio"):
        os.makedirs("audio")
        
    conn = sqlite3.connect("vinayaka.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS groups (id TEXT PRIMARY KEY, name TEXT, schedule_time TEXT, alarm_tone_path TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS students (device_token TEXT PRIMARY KEY, name TEXT, group_id TEXT)''')
    conn.commit()
    conn.close()

# Initialize Database on Startup
init_db()

@app.get("/api/get-data")
async def get_data():
    conn = sqlite3.connect("vinayaka.db")
    c = conn.cursor()
    c.execute("SELECT * FROM groups")
    groups = [{"id": r[0], "name": r[1], "schedule_time": r[2], "alarm_tone_path": r[3]} for r in c.fetchall()]
    c.execute("SELECT * FROM students")
    students = [{"device_token": r[0], "name": r[1], "group_id": r[2]} for r in c.fetchall()]
    conn.close()
    return {"groups": groups, "students": students}

@app.post("/api/create-group")
async def create_group(group_name: str = Form(...)):
    # Unique UNIX timestamp based ID allocation
    gid = f"g_{int(datetime.datetime.now().timestamp())}"
    conn = sqlite3.connect("vinayaka.db")
    c = conn.cursor()
    c.execute("INSERT INTO groups VALUES (?, ?, ?, ?)", (gid, group_name, "07:00", "default.mp3"))
    conn.commit()
    conn.close()
    return {"status": "success"}

@app.post("/api/delete-group")
async def delete_group(group_id: str = Form(...)):
    conn = sqlite3.connect("vinayaka.db")
    c = conn.cursor()
    c.execute("DELETE FROM groups WHERE id = ?", (group_id,))
    c.execute("UPDATE students SET group_id = 'Unassigned' WHERE group_id = ?", (group_id,))
    conn.commit()
    conn.close()
    return {"status": "deleted"}

@app.post("/schedule/")
async def schedule_broadcast(group_id: str = Form(...), file: UploadFile = File(...)):
    # Safely write the incoming voice note stream into the 'audio' directory
    file_path = f"audio/{file.filename}"
    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())
    return {"status": "broadcast_queued"}

