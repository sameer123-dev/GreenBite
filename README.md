# GreenBite – Smart Surplus Food Redistribution Platform

**Project type:** Academic web application prototype  
**Technology:** Python, Flask, SQLite, HTML, CSS and JavaScript  
**GitHub repository:** https://github.com/sameer123-dev/GreenBite

GreenBite is a web application prototype for coordinating surplus-food donations. Food donors can publish available food, NGOs can browse listings and request collection, and donors can review those requests and update the donation status. An administrator can view a summary of platform activity and the registered-user list.

GreenBite is currently an academic prototype. It is not a live food-rescue service and does not provide food-safety certification, transport or logistics. Sample records in the application are demonstration data, not verified donations or evidence of social impact.

## 1. Planning and Project Overview

### 1.1 Project aim

The project aims to provide one place where organisations with surplus food can list it and NGOs can find available donations and request collection. The application records the request decision and the progress of each donation.

### 1.2 Objectives

- Provide separate interfaces for donors, NGOs and administrators.
- Let donors create and manage surplus-food listings.
- Let NGOs browse available listings and submit collection requests.
- Let donors accept or reject requests and update donation progress.
- Store user, donation and request information in a database.
- Give administrators an overview of platform activity and registered users.

### 1.3 Intended users

- **Donors:** restaurants, hotels, canteens, event organisers and other organisations with surplus food.
- **NGOs:** organisations that may collect and redistribute available food.
- **Administrators:** users who oversee platform information and registered accounts.

### 1.4 Project scope

The current prototype includes registration and login, role-based dashboards, food listings, collection requests, donor decisions, donation-status updates and basic administration. Identity verification, food inspection, transport arrangements and notification services are outside the current scope.

## 2. Problem Identification

Food businesses and institutions may have edible surplus while community organisations may not know what is available, where it is located or whether it can still be collected. When this information is shared through separate calls and messages, keeping track of listings and collection requests can become difficult.

GreenBite addresses this coordination issue in a limited, software-based way. It gives donors a place to publish listings and gives NGOs a place to view them and request collection. The application does not, by itself, solve food insecurity or prevent food waste. Those outcomes depend on real organisations using the system, safe food handling, timely collection and effective operations.

### Proposed workflow

1. A donor creates a food listing with details such as its title, category, quantity, description, location and pickup deadline.
2. An NGO browses the available listings and submits a collection request.
3. The donor reviews the request and accepts or rejects it.
4. For an accepted request, the donor can update the donation status as it moves through collection and completion.

## 3. Requirements and Analysis

### 3.1 Functional requirements

1. Users can register and sign in using the supported roles.
2. Donors can create and view their food listings.
3. NGOs can browse available food listings.
4. NGOs can submit a collection request for an available listing.
5. The same NGO cannot submit more than one request for the same donation.
6. Donors can accept or reject pending requests.
7. Donors can update a donation's status through the available status options.
8. Administrators can view platform summary information and the registered-user list.
9. Application data is stored in SQLite.

### 3.2 Non-functional requirements

- Role checks restrict access to role-specific actions.
- Passwords are stored as hashes rather than plain text.
- The interface is intended to work in mobile and desktop browsers.
- Application code, templates, static files and documentation are kept in separate folders.
- A public deployment would need additional security, privacy, availability and operational controls.

### 3.3 Technologies used

| Part | Technology | Use in the project |
|---|---|---|
| Page structure | HTML | Pages, forms and content |
| Styling | CSS | Layout and responsive presentation |
| Browser interactions | JavaScript | Client-side behaviour |
| Backend | Python and Flask | Routes, login, role checks and application logic |
| Database | SQLite | User accounts, donations and requests |

## 4. System Design

### 4.1 Architecture

The browser displays the HTML pages, CSS and JavaScript. Requests are sent to the Flask application, which handles login, role checks, input processing and the donation workflow. SQLite stores the user, donation and request records.

```mermaid
flowchart LR
    U[Browser: HTML, CSS and JavaScript] --> F[Flask application]
    F --> A[Authentication and role checks]
    F --> W[Donation and request workflow]
    A --> DB[(SQLite database)]
    W --> DB
    DB --> T1[Users]
    DB --> T2[Donations]
    DB --> T3[Collection requests]
```

### 4.2 Donation and request workflow

```mermaid
flowchart TD
    A[Donor signs in] --> B[Creates food listing]
    B --> C[Listing is Available]
    C --> D[NGO browses listings]
    D --> E[NGO submits collection request]
    E --> F[Donor reviews request]
    F -->|Reject| G[Request is Rejected]
    F -->|Accept| H[Request is Accepted]
    H --> I[Donation status becomes Requested]
    I --> J[Donor records Picked Up]
    J --> K[Donor records Completed]
```

### 4.3 Main data entities

- **Users:** name, email, password hash, role, organisation, location and account creation time.
- **Donations:** donor reference, food title, category, quantity, unit, description, location, pickup deadline and status.
- **Requests:** donation reference, NGO reference, message, request status and creation time.

The SQLite tables and their relationships are created by the Flask application. A database uniqueness constraint prevents the same NGO from requesting the same donation more than once.

### 4.4 Status handling

- **Donation status:** Available, Requested, Picked Up, Completed or Expired. The current interface allows the donor to set the supported statuses; an automatic expiry scheduler is not included.
- **Request status:** Pending, Accepted, Rejected or Completed.

When a donor accepts a request, the donation status changes to Requested and other pending requests for that donation are rejected. When the donor marks the donation Completed, the accepted request is also marked Completed.

### 4.5 Design files

The `docs/` folder contains the supporting design material:

- `project_scope.md` – project purpose, scope and boundaries.
- `system_design.md` – system structure, roles, data and workflow.
- `test_plan.md` – manual test scenarios and evidence guidance.
- `greenbite_architecture.svg` – architecture diagram.

## 5. Development

### 5.1 Project structure

```text
GreenBite/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env.example
├── docs/
│   ├── project_scope.md
│   ├── system_design.md
│   ├── test_plan.md
│   └── greenbite_architecture.svg
├── static/
│   ├── css/style.css
│   └── js/app.js
└── templates/
    ├── base.html
    ├── index.html
    ├── login.html
    ├── register.html
    ├── error.html
    ├── dashboard_admin.html
    ├── dashboard_donor.html
    ├── dashboard_ngo.html
    ├── admin_users.html
    ├── donation_detail.html
    └── donation_form.html
```

### 5.2 Main application modules

- **Accounts and login:** registration and sign-in for donor and NGO accounts, plus seeded demonstration accounts for the administrator and sample users.
- **Donor dashboard:** create food listings, view the donor's listings and review incoming requests.
- **NGO dashboard:** browse available donations and submit collection requests.
- **Request handling:** accept or reject pending requests; duplicate requests from the same NGO are prevented.
- **Donation tracking:** update a donation to the available collection statuses.
- **Admin pages:** view a platform summary and the registered-user list.
- **Database:** SQLite stores application records, and the application hashes account passwords.

### 5.3 Development approach

The application is built as a Flask project using server-rendered HTML templates, separate CSS and JavaScript files, and an SQLite database. Keeping these parts in separate folders makes the project easier to run, inspect and maintain.

## 6. Implementation and Running the Project

### 6.1 Requirements

- Python 3
- `pip`
- A terminal or command prompt
- A modern web browser

### 6.2 Run locally

Create and activate a virtual environment:

```bash
python -m venv .venv
```

```bash
# Windows
.venv\Scripts\activate

# macOS, Linux or Termux
source .venv/bin/activate
```

Install the required package and start the application:

```bash
pip install -r requirements.txt
python app.py
```

Open the local address shown in the terminal. The usual Flask development address is `http://127.0.0.1:5000`.

### 6.3 Demonstration accounts

The application creates the following demonstration accounts when it initialises the database. All three use the password `GreenBite123!`:

| Role | Email |
|---|---|
| Admin | `admin@greenbite.demo` |
| Donor | `donor@greenbite.demo` |
| NGO | `ngo@greenbite.demo` |

These accounts and the sample listings are for local demonstration only. Do not use the demonstration password for a real account or public deployment.

### 6.4 Running and deployment notes

The project has been run locally by a team member on an Android phone using Termux. This confirms a local demonstration environment; it does not mean that GreenBite is deployed as a public service or used by external NGOs.

Before deploying the application publicly, replace the development secret key, use HTTPS, add CSRF protection and stronger input validation, review session settings, arrange database backups and logging, and run the application with a production server.

## 7. Testing and Verification

### 7.1 Test approach

The following table lists manual checks for the main application functions. It gives the expected result for each scenario; it is not a record that every test has passed. Test results should only be marked as passed after the check has been run and evidence such as a screenshot or log has been saved.

| Test ID | Test scenario | Expected result |
|---|---|---|
| T01 | Open the home page | The landing page loads and available sample listings are shown. |
| T02 | Sign in with the donor demo account | The donor dashboard opens. |
| T03 | Create a donation with valid details | The listing is saved and appears in the donor's listings. |
| T04 | Submit a donation without required details | The application displays validation feedback and does not save the incomplete listing. |
| T05 | Sign in with the NGO demo account | The NGO dashboard shows available listings. |
| T06 | Request an available donation | A request is created and can be seen by the donor. |
| T07 | Request the same donation twice from one NGO | The duplicate request is prevented. |
| T08 | Donor accepts a pending request | The request becomes Accepted and the donation becomes Requested. |
| T09 | Donor updates the donation to Picked Up and Completed | The selected status is saved and displayed. |
| T10 | NGO attempts an action reserved for donors | Access is denied. |
| T11 | Admin opens the overview and user directory | The summary information and user list are displayed. |
| T12 | Open `/health` | The application returns its health response. |

### 7.2 Results and evidence

The project has been run and manually used by a team member on an Android phone. The repository contains the application and a test plan, but it does not contain a completed test-results sheet with dated evidence for every scenario. For that reason, this README does not give a test pass rate or state that all planned tests have passed.

### 7.3 What the prototype demonstrates

The application provides donor and NGO dashboards, food listings, collection requests, donor decisions, donation-status updates and an administrator overview. These are functions of the software. They are not measurements of meals delivered, food waste prevented or people supported.

## 8. Results and Discussion

The completed prototype brings the main listing and collection-request steps into one application. Separate dashboards give donors, NGOs and administrators access to the parts of the system relevant to their roles. SQLite stores account, donation and request information, while the status fields provide a basic record of request and collection progress.

The project demonstrates the proposed workflow in a local software prototype. It has not been evaluated through a field pilot, interviews with participating organisations or a measured impact study. Its usefulness in practice would depend on accurate listings, timely collection, safe food handling and participation by donors and NGOs.

## 9. Limitations

- Donor and NGO identities are not independently verified.
- The application does not inspect food or certify its safety, temperature, allergens or handling conditions.
- Delivery partners, live pickup tracking, maps and route planning are not included.
- Automatic expiry scheduling and reminders are not included.
- Email, SMS and push notifications are not included.
- The project has no measured field impact or verified real-world donation records.
- The current setup is intended for academic demonstration, not production use.

## 10. Conclusion

GreenBite is a browser-based prototype for coordinating surplus-food listings and collection requests. It includes role-based access for donors, NGOs and administrators, along with food listing creation, request handling and donation-status updates backed by SQLite. The project provides a base for further development, but it is not a complete food redistribution service. Verification, food-safety processes, collection operations and real-world evaluation would be needed before it could be used in practice.

## 11. Future Work

The following improvements could be considered in later versions:

1. **Organisation verification:** add a process for checking donor and NGO accounts.
2. **Food-safety information:** include details about preparation time, storage, allergens and handling, with appropriate human checks.
3. **Notifications:** send email, SMS or push notifications about new requests, decisions and pickup reminders.
4. **Expiry management:** add automatic listing expiry and reminder tasks.
5. **Location features:** add map-based discovery and distance information while protecting user privacy.
6. **Collection coordination:** support delivery-partner assignment and pickup confirmation.
7. **Security and deployment:** add CSRF protection, stronger validation, secure configuration, HTTPS, backups and production hosting.
8. **Accessibility and usability:** test the interface with more users and devices, then improve accessibility and ease of use.
9. **Pilot evaluation:** run a small pilot with participating organisations and record verifiable information such as listings created, requests completed and collection times.

## 12. Project Team

| S. No. | Team member | Student ID |
|---:|---|---|
| 1 | Sameer Gautam | S26CSEU3285 |
| 2 | Ayank Singh | S26CSEU3280 |
| 3 | Anshika Padhan | S26CSEU3212 |
| 4 | Sushant Sharma | S26CSEU3208 |
| 5 | Ranya Sharma | S26CSEU3225 |

## 13. Repository and License

The source code and supporting project files are available in the [GreenBite GitHub repository](https://github.com/sameer123-dev/GreenBite). No open-source license has been added. Unless a license is included, permission to reuse, modify or distribute this project should not be assumed.
