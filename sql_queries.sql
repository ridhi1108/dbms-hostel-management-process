-- Hostel Management System: SQL practice and demonstration queries
-- Compatible with the SQLite schema in database.sql.

-- 1. Display all students.
SELECT * FROM students ORDER BY full_name;

-- 2. Search students by name, student code, or course.
SELECT id, student_code, full_name, course
FROM students
WHERE full_name LIKE '%Aarav%'
   OR student_code LIKE '%Aarav%'
   OR course LIKE '%Aarav%';

-- 3. Display students with their active room (LEFT JOIN).
SELECT s.student_code, s.full_name, r.room_number, a.check_in
FROM students AS s
LEFT JOIN allocations AS a
       ON a.student_id = s.id AND a.status = 'Active'
LEFT JOIN rooms AS r ON r.id = a.room_id
ORDER BY s.full_name;

-- 4. Count students in each course (GROUP BY).
SELECT course, COUNT(*) AS total_students
FROM students
GROUP BY course
ORDER BY total_students DESC;

-- 5. Show courses having more than 10 students (HAVING).
SELECT course, COUNT(*) AS total_students
FROM students
GROUP BY course
HAVING COUNT(*) > 10
ORDER BY total_students DESC;

-- 6. Calculate total paid and pending fee amounts.
SELECT
    SUM(CASE WHEN status = 'Paid' THEN amount ELSE 0 END) AS total_paid,
    SUM(CASE WHEN status = 'Pending' THEN amount ELSE 0 END) AS total_pending
FROM payments;

-- 7. Show pending payments with student details (INNER JOIN).
SELECT s.student_code, s.full_name, p.amount, p.payment_month, p.status
FROM payments AS p
INNER JOIN students AS s ON s.id = p.student_id
WHERE p.status = 'Pending'
ORDER BY p.amount DESC;

-- 8. Show rooms and active occupant count (correlated subquery).
SELECT r.room_number, r.capacity,
       (SELECT COUNT(*)
        FROM allocations AS a
        WHERE a.room_id = r.id AND a.status = 'Active') AS occupants
FROM rooms AS r
ORDER BY r.room_number;

-- 9. Find students who have at least one complaint (subquery).
SELECT student_code, full_name
FROM students
WHERE id IN (SELECT student_id FROM complaints);

-- 10. Count complaints by category and status.
SELECT category, status, COUNT(*) AS complaint_count
FROM complaints
GROUP BY category, status
ORDER BY category, status;

-- 11. Add a student (replace sample values before running).
-- INSERT INTO students
-- (student_code, full_name, gender, course, year, phone, email, admission_date)
-- VALUES ('STU9001', 'Demo Student', 'Other', 'MCA', 1, '9000000000',
--         'demo9001@example.edu', '2026-12-03');

-- 12. Update a student's phone number (replace the student_code).
-- UPDATE students
-- SET phone = '9111111111'
-- WHERE student_code = 'STU9001';

-- 13. Delete a demo student only (replace the student_code carefully).
-- DELETE FROM students
-- WHERE student_code = 'STU9001';

-- 14. Show visitors with student details.
SELECT v.visitor_name, v.relationship, v.visit_date, s.full_name
FROM visitors AS v
INNER JOIN students AS s ON s.id = v.student_id
ORDER BY v.visit_date DESC;

-- 15. Room occupancy percentage.
SELECT
    COUNT(DISTINCT CASE WHEN a.status = 'Active' THEN a.room_id END) * 100.0
    / NULLIF(COUNT(r.id), 0) AS occupied_room_percentage
FROM rooms AS r
LEFT JOIN allocations AS a ON a.room_id = r.id;
