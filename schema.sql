CREATE TABLE students (
  student_id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  email TEXT UNIQUE,
  phone TEXT,
  course TEXT,
  guardian TEXT
);
CREATE TABLE rooms (
  room_id INTEGER PRIMARY KEY AUTOINCREMENT,
  room_no TEXT NOT NULL UNIQUE,
  block TEXT NOT NULL,
  capacity INTEGER NOT NULL CHECK (capacity BETWEEN 1 AND 6),
  rent REAL NOT NULL CHECK (rent >= 0)
);
CREATE TABLE allocations (
  alloc_id INTEGER PRIMARY KEY AUTOINCREMENT,
  student_id INTEGER NOT NULL REFERENCES students(student_id) ON DELETE CASCADE,
  room_id INTEGER NOT NULL REFERENCES rooms(room_id),
  join_date TEXT NOT NULL,
  leave_date TEXT
);
CREATE TABLE fees (
  fee_id INTEGER PRIMARY KEY AUTOINCREMENT,
  student_id INTEGER NOT NULL REFERENCES students(student_id) ON DELETE CASCADE,
  month TEXT NOT NULL,
  amount REAL NOT NULL,
  status TEXT NOT NULL DEFAULT 'Pending' CHECK (status IN ('Paid','Pending'))
);

-- Trigger: block allocation when the room is full
CREATE TRIGGER trg_room_full BEFORE INSERT ON allocations
WHEN (SELECT COUNT(*) FROM allocations WHERE room_id = NEW.room_id AND leave_date IS NULL)
     >= (SELECT capacity FROM rooms WHERE room_id = NEW.room_id)
BEGIN SELECT RAISE(ABORT, 'Room is full'); END;

-- View: current allocations with names (JOIN)
CREATE VIEW v_allocations AS
SELECT a.alloc_id, s.name AS student, r.room_no, r.block, a.join_date, a.leave_date
FROM allocations a JOIN students s ON s.student_id = a.student_id
JOIN rooms r ON r.room_id = a.room_id;

INSERT INTO students (name,email,phone,course,guardian) VALUES
 ('Aman Verma','aman@mail.com','9876500001','B.Tech CSE','Rajesh Verma'),
 ('Simran Kaur','simran@mail.com','9876500002','BBA','Harpreet Singh'),
 ('Rohit Sharma','rohit@mail.com','9876500003','B.Sc','Vijay Sharma');
INSERT INTO rooms (room_no,block,capacity,rent) VALUES
 ('A-101','A',2,4500),('A-102','A',3,3500),('B-201','B',1,6000);
INSERT INTO allocations (student_id,room_id,join_date) VALUES (1,1,'2026-07-15'),(2,2,'2026-07-16');
INSERT INTO fees (student_id,month,amount,status) VALUES
 (1,'Nov 2026',4500,'Paid'),(2,'Nov 2026',3500,'Pending');
