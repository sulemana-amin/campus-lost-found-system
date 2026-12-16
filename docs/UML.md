# UML Diagrams — USTED Campus Lost & Found System

All diagrams are written in Mermaid markdown. Render them in GitHub, VS Code (Mermaid Preview extension), or https://mermaid.live

---

## 1. Use Case Diagram

```mermaid
graph TD
    Student((Student))
    Admin((Administrator))
    Visitor((Visitor))

    Student --> UC1[Register]
    Student --> UC2[Log in / Log out]
    Student --> UC3[Report lost item]
    Student --> UC4[Report found item]
    Student --> UC5[Edit own report]
    Student --> UC6[Delete own report]
    Student --> UC7[Search reports]
    Student --> UC8[View item detail]
    Student --> UC9[Submit claim]
    Student --> UC10[View notifications]

    Visitor --> UC7
    Visitor --> UC8

    Admin --> UC2
    Admin --> UC11[Review pending claims]
    Admin --> UC12[Approve claim]
    Admin --> UC13[Reject claim]
    Admin --> UC14[Delete any report]
    Admin --> UC15[Manage users]
    Admin --> UC16[View admin statistics]
```

---

## 2. Class Diagram

```mermaid
classDiagram
    class User {
        +int id
        +str name
        +str email
        +str password_hash
        +str role
        +datetime created_at
        +set_password(password)
        +check_password(password) bool
    }

    class Item {
        +int id
        +int user_id
        +str title
        +str description
        +str category
        +str location
        +str item_type
        +str status
        +str image_filename
        +datetime created_at
    }

    class Claim {
        +int id
        +int item_id
        +int claimant_id
        +str message
        +str claim_status
        +datetime created_at
    }

    class Notification {
        +int id
        +int user_id
        +str message
        +bool is_read
        +datetime created_at
    }

    User "1" --> "0..*" Item       : reports
    User "1" --> "0..*" Claim      : submits
    User "1" --> "0..*" Notification : receives
    Item "1" --> "0..*" Claim      : receives
```

---

## 3. Activity Diagram — Report an item

```mermaid
flowchart TD
    A([Student visits /report]) --> B{Logged in?}
    B -- No --> C[Redirect to /login]
    C --> D[Student logs in] --> A
    B -- Yes --> E[Fill report form]
    E --> F{All fields valid?}
    F -- No --> G[Show validation error] --> E
    F -- Yes --> H[Optionally attach photo]
    H --> I[Save Item to database]
    I --> J[Redirect to item detail page]
    J --> K([Student sees their new report])
```

---

## 4. Activity Diagram — Claim workflow

```mermaid
flowchart TD
    A([Student submits claim]) --> B{Own item?}
    B -- Yes --> C[Flash error: cannot claim own item]
    B -- No --> D{Duplicate claim?}
    D -- Yes --> E[Flash error: already submitted]
    D -- No --> F[Save Claim to database]
    F --> G[Create in-app Notification for reporter]
    G --> H[Send email to reporter via Brevo]
    H --> I([Admin reviews pending claims])
    I --> J{Decision}
    J -- Approve --> K[Set claim_status = approved]
    K --> L[Set item.status = resolved]
    J -- Reject --> M[Set claim_status = rejected]
    L --> N[Create Notification for claimant]
    M --> N
    N --> O[Send decision email via Brevo]
    O --> P([Claimant sees notification])
```

---

## 5. Sequence Diagram — Submit and approve a claim

```mermaid
sequenceDiagram
    actor Student
    actor Admin
    participant App
    participant DB
    participant Brevo

    Student->>App: POST /claim/<item_id>
    App->>DB: Check item exists and is open
    DB-->>App: Item found
    App->>DB: Check no duplicate claim
    DB-->>App: No duplicate
    App->>DB: INSERT Claim (pending)
    App->>DB: INSERT Notification (reporter)
    App->>Brevo: send_claim_received_email()
    Brevo-->>App: 200 OK (or sandbox log)
    App-->>Student: Flash "claim submitted", redirect to dashboard

    Admin->>App: POST /admin/claim/<id>/approved
    App->>DB: UPDATE claim_status = approved
    App->>DB: UPDATE item.status = resolved
    App->>DB: INSERT Notification (claimant)
    App->>Brevo: send_claim_decision_email()
    Brevo-->>App: 200 OK
    App-->>Admin: Flash "Claim approved", redirect to admin panel
```

---

## 6. Entity-Relationship Diagram

```mermaid
erDiagram
    USER {
        int id PK
        string name
        string email
        string password_hash
        string role
        datetime created_at
    }
    ITEM {
        int id PK
        int user_id FK
        string title
        string description
        string category
        string location
        string item_type
        string status
        string image_filename
        datetime created_at
    }
    CLAIM {
        int id PK
        int item_id FK
        int claimant_id FK
        string message
        string claim_status
        datetime created_at
    }
    NOTIFICATION {
        int id PK
        int user_id FK
        string message
        bool is_read
        datetime created_at
    }

    USER ||--o{ ITEM        : "reports"
    USER ||--o{ CLAIM       : "submits"
    USER ||--o{ NOTIFICATION: "receives"
    ITEM ||--o{ CLAIM       : "has"
```
