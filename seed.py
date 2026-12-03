import sqlite3, random
from datetime import date, timedelta
from pathlib import Path

DB = Path(__file__).resolve().parent / "hostel.db"
# Create the schema here too, so seed.py can be run independently.
conn_schema = sqlite3.connect(DB)
conn_schema.executescript("""
CREATE TABLE IF NOT EXISTS students (id INTEGER PRIMARY KEY AUTOINCREMENT, student_code TEXT UNIQUE NOT NULL, full_name TEXT NOT NULL, gender TEXT NOT NULL, course TEXT NOT NULL, year INTEGER NOT NULL, phone TEXT NOT NULL, email TEXT UNIQUE NOT NULL, guardian_name TEXT, guardian_phone TEXT, address TEXT, admission_date TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS rooms (id INTEGER PRIMARY KEY AUTOINCREMENT, room_number TEXT UNIQUE NOT NULL, room_type TEXT NOT NULL, capacity INTEGER NOT NULL CHECK(capacity > 0), monthly_fee REAL NOT NULL CHECK(monthly_fee >= 0), floor INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'Available');
CREATE TABLE IF NOT EXISTS allocations (id INTEGER PRIMARY KEY AUTOINCREMENT, student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE, room_id INTEGER NOT NULL REFERENCES rooms(id), check_in TEXT NOT NULL, check_out TEXT, status TEXT NOT NULL DEFAULT 'Active');
CREATE TABLE IF NOT EXISTS payments (id INTEGER PRIMARY KEY AUTOINCREMENT, student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE, amount REAL NOT NULL, payment_date TEXT NOT NULL, payment_month TEXT NOT NULL, method TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Paid', reference TEXT);
CREATE TABLE IF NOT EXISTS complaints (id INTEGER PRIMARY KEY AUTOINCREMENT, student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE, category TEXT NOT NULL, description TEXT NOT NULL, complaint_date TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Open', priority TEXT NOT NULL DEFAULT 'Normal');
CREATE TABLE IF NOT EXISTS visitors (id INTEGER PRIMARY KEY AUTOINCREMENT, student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE, visitor_name TEXT NOT NULL, relationship TEXT, visit_date TEXT NOT NULL, in_time TEXT, out_time TEXT, purpose TEXT);
""")
conn_schema.close()
random.seed(42)
first_names = ["Aarav","Aditi","Arjun","Ananya","Dev","Diya","Ishaan","Isha","Kabir","Kavya","Manav","Meera","Neha","Rohan","Simran","Vihaan","Zoya","Rahul","Priya","Karan"]
last_names = ["Sharma","Singh","Kaur","Verma","Gupta","Patel","Mehta","Khan","Joshi","Malhotra","Gill","Bansal","Kapoor","Reddy","Das"]
courses = ["BCA","B.Tech Computer Science","BBA","B.Com","BA","B.Sc","MCA","MBA","B.Tech Mechanical","B.Tech Civil"]
conn = sqlite3.connect(DB)
conn.execute("PRAGMA foreign_keys=ON")
conn.executescript("""
DELETE FROM visitors; DELETE FROM complaints; DELETE FROM payments;
DELETE FROM allocations; DELETE FROM students; DELETE FROM rooms;
""")
rooms=[]
for floor in range(1,5):
    for n in range(1,16):
        number=f"{floor}{n:02d}"
        typ=random.choice(["Single","Double","Triple"])
        cap={"Single":1,"Double":2,"Triple":3}[typ]
        fee={"Single":9000,"Double":6500,"Triple":5000}[typ]
        cur=conn.execute("INSERT INTO rooms(room_number,room_type,capacity,monthly_fee,floor,status) VALUES(?,?,?,?,?,'Available')",
                         (number,typ,cap,fee,floor))
        rooms.append((cur.lastrowid,cap))
students=[]
for i in range(1,801):
    name=f"{random.choice(first_names)} {random.choice(last_names)}"
    gender=random.choice(["Female","Male","Other"])
    code=f"STU{i:04d}"
    email=f"student{i:04d}@example.edu"
    admission=(date(2024,7,1)+timedelta(days=random.randint(0,850))).isoformat()
    cur=conn.execute("""INSERT INTO students(student_code,full_name,gender,course,year,phone,email,guardian_name,
        guardian_phone,address,admission_date) VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
        (code,name,gender,random.choice(courses),random.randint(1,4),f"9{random.randint(100000000,999999999)}",
         email,f"{random.choice(first_names)} {random.choice(last_names)}",f"9{random.randint(100000000,999999999)}",
         random.choice(["Patiala, Punjab","Ludhiana, Punjab","Chandigarh","Ambala, Haryana","Delhi","Jaipur, Rajasthan"]),admission))
    students.append(cur.lastrowid)

# Allocate students to rooms without exceeding capacity.
room_load=[0]*len(rooms)
for sid in students[:520]:
    choices=[i for i,(rid,cap) in enumerate(rooms) if room_load[i] < cap]
    if not choices: break
    idx=random.choice(choices); rid,cap=rooms[idx]; room_load[idx]+=1
    conn.execute("INSERT INTO allocations(student_id,room_id,check_in,status) VALUES(?,?,?,'Active')",
                 (sid,rid,(date.today()-timedelta(days=random.randint(1,300))).isoformat()))

for sid in students:
    for m in range(random.randint(1,3)):
        paid=random.choice([True,True,True,False])
        conn.execute("""INSERT INTO payments(student_id,amount,payment_date,payment_month,method,status,reference)
            VALUES(?,?,?,?,?,?,?)""",
            (sid,random.choice([5000,6500,9000]),(date.today()-timedelta(days=random.randint(0,120))).isoformat(),
             f"2026-{random.randint(1,12):02d}",random.choice(["UPI","Cash","Bank Transfer"]),
             "Paid" if paid else "Pending",f"PAY-{sid}-{m+1}"))
for _ in range(180):
    sid=random.choice(students)
    conn.execute("""INSERT INTO complaints(student_id,category,description,complaint_date,status,priority)
        VALUES(?,?,?,?,?,?)""",
        (sid,random.choice(["Electrical","Plumbing","Cleanliness","Wi-Fi","Furniture","Security"]),
         random.choice(["Fan is not working","Water supply needs attention","Wi-Fi connection is unstable",
                        "Room cleaning requested","Desk repair required","Light needs replacement"]),
         (date.today()-timedelta(days=random.randint(0,90))).isoformat(),
         random.choice(["Open","In Progress","Resolved"]),random.choice(["Low","Normal","High"])))
for _ in range(120):
    sid=random.choice(students)
    conn.execute("""INSERT INTO visitors(student_id,visitor_name,relationship,visit_date,in_time,out_time,purpose)
        VALUES(?,?,?,?,?,?,?)""",
        (sid,f"{random.choice(first_names)} {random.choice(last_names)}",random.choice(["Parent","Sibling","Friend","Relative"]),
         (date.today()-timedelta(days=random.randint(0,60))).isoformat(),"14:00","17:00","Personal visit"))
conn.commit()
print("Database seeded successfully:")
for table in ["students","rooms","allocations","payments","complaints","visitors"]:
    print(f"{table}: {conn.execute('SELECT COUNT(*) FROM '+table).fetchone()[0]} records")
print("800 student records created, plus rooms and related operational records.")
conn.close()
