# Rural Connect - Data Flow Diagrams

## Level 0 (Context Diagram)

```mermaid
graph LR
    U[Users/Villagers] -->|Submit complaints, feedback,<br>reviews, registrations,<br>donations| RC((Rural Connect<br>System))
    A[Admin] -->|Manage users, complaints,<br>send alerts, track donations| RC
    RC -->|Status updates, alerts,<br>notifications| U
    RC -->|Reports, statistics,<br>system status| A
```

## Level 1 (Detailed Process Breakdown)

```mermaid
graph TB
    %% External Entities
    U[Users/Villagers]
    A[Admin]

    %% Processes
    P1((1.<br>User Auth<br>Module))
    P2((2.<br>Complaint<br>Management))
    P3((3.<br>Feedback &<br>Review System))
    P4((4.<br>Volunteer<br>Management))
    P5((5.<br>Donation<br>Module))
    P6((6.<br>Alert &<br>Notification))

    %% Data Stores
    DS1[(User DB)]
    DS2[(Complaint DB)]
    DS3[(Feedback &<br>Review DB)]
    DS4[(Volunteer DB)]
    DS5[(Donation<br>Records)]
    DS6[(Notification<br>Log)]

    %% User Flows
    U -->|Register/Login| P1
    U -->|Submit Complaints| P2
    U -->|Submit Feedback<br>& Reviews| P3
    U -->|Register as<br>Volunteer| P4
    U -->|Make Donations| P5
    P6 -->|Receive Alerts| U

    %% Admin Flows
    A -->|User Management| P1
    A -->|Monitor & Update<br>Status| P2
    A -->|Review Feedback| P3
    A -->|Verify Volunteers| P4
    A -->|Track Donations| P5
    A -->|Send Alerts| P6

    %% Process to DataStore Flows
    P1 -->|Store User Data| DS1
    P1 -->|Retrieve User Info| DS1
    P2 -->|Store Complaints| DS2
    P2 -->|Update Status| DS2
    P3 -->|Store Feedback<br>& Reviews| DS3
    P3 -->|Retrieve Reviews| DS3
    P4 -->|Store Volunteer<br>Details| DS4
    P4 -->|Update Status| DS4
    P5 -->|Record Transactions| DS5
    P5 -->|Generate Reports| DS5
    P6 -->|Log Notifications| DS6
    P6 -->|Fetch Alerts| DS6

    %% Cross-Process Flows
    P1 -->|Auth Status| P2
    P1 -->|Auth Status| P3
    P1 -->|Auth Status| P4
    P1 -->|Auth Status| P5
    P2 -->|Trigger Alert| P6
    P4 -->|Trigger Alert| P6
    P5 -->|Trigger Alert| P6

    %% Styling
    classDef process fill:#f9f,stroke:#333,stroke-width:2px
    classDef entity fill:#bbf,stroke:#333,stroke-width:2px
    classDef datastore fill:#dfd,stroke:#333,stroke-width:2px
    
    class P1,P2,P3,P4,P5,P6 process
    class U,A entity
    class DS1,DS2,DS3,DS4,DS5,DS6 datastore
```

## Diagram Explanations

### Level 0 (Context Diagram)
This diagram shows the highest-level view of the Rural Connect system, depicting:
- Users/Villagers interacting with the system
- Admin managing the system
- Basic data flows between entities

### Level 1 (Detailed Process Breakdown)
This diagram breaks down the system into six main processes:
1. **User Authentication Module**
   - Handles registration and login
   - Manages user data
   - Provides authentication status to other modules

2. **Complaint Management**
   - Processes complaint submissions
   - Tracks complaint status
   - Enables admin monitoring

3. **Feedback & Review System**
   - Manages feedback submissions
   - Handles review system
   - Stores and retrieves user reviews

4. **Volunteer Management**
   - Processes volunteer registrations
   - Handles volunteer verification
   - Manages volunteer database

5. **Donation Module**
   - Processes donations
   - Records transactions
   - Generates financial reports

6. **Alert & Notification System**
   - Handles system notifications
   - Manages alerts
   - Logs communication history

### Data Stores
The diagram shows six main data stores:
- User Database
- Complaint Database
- Feedback & Review Database
- Volunteer Database
- Donation Records
- Notification Log

### Key Features of the Diagram
- Shows data flow between processes
- Illustrates database interactions
- Depicts cross-module communications
- Shows authentication dependencies
- Represents notification triggers