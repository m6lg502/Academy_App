from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timedelta
from pydantic import BaseModel
import sqlite3

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB_NAME = "football_app.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS subscribers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT UNIQUE,
            plan_name TEXT,
            price_paid TEXT,
            end_timestamp TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

class FootballCheckoutData(BaseModel):
    name: str
    phone: str
    plan_type: str
    card_number: str
    card_cvv: str

# نموذج التحقق برقم الجوال فقط
class LoginData(BaseModel):
    phone: str

@app.get("/")
def home():
    return {"status": "سيرفر 1kick الذكي جاهز!"}

# مسار الاشتراك والدفع الجديد
@app.post("/football_checkout")
def football_checkout(data: FootballCheckoutData):
    if len(data.card_number) < 16 or len(data.card_cvv) < 3:
        return {"success": False, "error": "بيانات البطاقة غير صالحة!"}
        
    now = datetime.now()
    if data.plan_type.lower() == "yearly":
        days = 365
        plan_name = "العضوية السنوية للملاعب 🏆"
        price = "499 ريال"
    else:
        days = 30
        plan_name = "العضوية الشهرية للملاعب ⚽"
        price = "59 ريال"
        
    end_datetime = now + timedelta(days=days)
    end_timestamp_str = end_datetime.isoformat()
    
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO subscribers (name, phone, plan_name, price_paid, end_timestamp)
            VALUES (?, ?, ?, ?, ?)
        ''', (data.name, data.phone, plan_name, price, end_timestamp_str))
        conn.commit()
        conn.close()
        
        return {
            "success": True,
            "message": f"تم تفعيل اشتراكك بنجاح يا كابتن {data.name}! 👋",
            "name": data.name,
            "phone": data.phone,
            "plan_name": plan_name,
            "price_paid": price,
            "end_timestamp": end_timestamp_str
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

# مسار تسجيل الدخول السريع وفحص قاعدة البيانات
@app.post("/football_login")
def football_login(data: LoginData):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT name, phone, plan_name, price_paid, end_timestamp FROM subscribers WHERE phone = ?", (data.phone,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                "success": True,
                "message": f"مرحباً بعودتك يا كابتن {row[0]}! ⚽",
                "name": row[0],
                "phone": row[1],
                "plan_name": row[2],
                "price_paid": row[3],
                "end_timestamp": row[4]
            }
        else:
            return {"success": False, "error": "رقم الجوال هذا غير مسجل لدينا! يرجى الاشتراك أولاً."}
    except Exception as e:
        return {"success": False, "error": str(e)}