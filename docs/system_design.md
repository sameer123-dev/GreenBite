# GreenBite — System Design Notes

## 1. Purpose
GreenBite is an academic web prototype intended to improve coordination between surplus-food donors and recipient NGOs. It records food listings, collection requests and status changes in one shared workflow.

## 2. Roles and responsibilities
- **Donor:** registers, creates surplus-food listings, reviews NGO requests, accepts or declines a request, and updates collection status.
- **NGO:** registers, browses available listings, submits a collection request and tracks its request status.
- **Admin:** views platform-level summary metrics and the registered user directory.

## 3. Architecture
The browser renders HTML templates styled with CSS and enhanced with JavaScript. Flask handles routes, authentication, role checks, validation and business rules. SQLite persists users, donations and requests. Passwords are stored as Werkzeug password hashes rather than plain text.

```mermaid
flowchart LR
  B[Browser: HTML / CSS / JS] --> R[Flask Routes]
  R --> A[Authentication & Role Checks]
  R --> S[Donation and Request Services]
  A --> DB[(SQLite Database)]
  S --> DB
  DB --> D[Users]
  DB --> L[Donations]
  DB --> Q[Collection Requests]
```

## 4. Main workflow
```mermaid
flowchart TD
  A[Donor signs in] --> B[Create food listing]
  B --> C[Listing becomes Available]
  C --> D[NGO browses available food]
  D --> E[NGO submits collection request]
  E --> F[Donor reviews request]
  F -->|Decline| G[Request marked Rejected]
  F -->|Accept| H[Request marked Accepted]
  H --> I[Donation marked Requested]
  I --> J[Donor records Picked Up]
  J --> K[Donor records Completed]
```

## 5. Data model
- **users:** id, name, email, password_hash, role, organisation, location, created_at.
- **donations:** id, donor_id, title, category, quantity, unit, description, location, pickup_deadline, status, created_at.
- **requests:** id, donation_id, ngo_id, message, status, created_at. A unique constraint prevents the same NGO from requesting the same donation twice.

## 6. Status model
Donation status: Available → Requested → Picked Up → Completed. Expired is reserved as a future state; automatic expiry processing is not implemented in this prototype.

Request status: Pending → Accepted or Rejected. On acceptance, other pending requests for that donation are rejected to avoid multiple accepted collection requests.

## 7. Current prototype boundaries
The app does not include live maps, route optimisation, SMS/email notifications, payment, food-safety certification, identity verification, temperature sensors or an integrated delivery fleet. Food condition, allergens, handling and collection arrangements must be confirmed directly between organisations. Demo seed data is illustrative and is not field evidence.
