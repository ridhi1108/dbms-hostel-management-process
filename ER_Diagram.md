# Hostel Management System – ER Diagram

```mermaid
erDiagram
    STUDENTS ||--o{ ALLOCATIONS : has
    ROOMS ||--o{ ALLOCATIONS : assigned_through
    STUDENTS ||--o{ PAYMENTS : makes
    STUDENTS ||--o{ COMPLAINTS : submits
    STUDENTS ||--o{ VISITORS : receives

    STUDENTS {
        INTEGER id PK
        TEXT student_code UK
        TEXT full_name
        TEXT email UK
        TEXT course
    }
    ROOMS {
        INTEGER id PK
        TEXT room_number UK
        TEXT room_type
        INTEGER capacity
        REAL monthly_fee
    }
    ALLOCATIONS {
        INTEGER id PK
        INTEGER student_id FK
        INTEGER room_id FK
        TEXT check_in
        TEXT check_out
        TEXT status
    }
    PAYMENTS {
        INTEGER id PK
        INTEGER student_id FK
        REAL amount
        TEXT payment_date
        TEXT payment_month
        TEXT status
    }
    COMPLAINTS {
        INTEGER id PK
        INTEGER student_id FK
        TEXT category
        TEXT description
        TEXT status
    }
    VISITORS {
        INTEGER id PK
        INTEGER student_id FK
        TEXT visitor_name
        TEXT visit_date
    }
```

## Relationship explanation

- One student can have many allocation records over time.
- One room can appear in many allocation records over time.
- One student can make many payments.
- One student can submit many complaints.
- One student can have many visitor records.
- `allocations` connects `students` and `rooms`.
