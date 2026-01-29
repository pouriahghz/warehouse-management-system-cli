---

# Warehouse Management System (WMS) – CLI Version

A fully-featured **Warehouse Management System (WMS)** implemented in **Python**, designed as a **command-line interface (CLI)** application.
This project is built for educational purposes but follows clean architecture principles, robust input validation, persistent storage, and role-based access control, making it suitable for **A+ level academic submission** and portfolio presentation.

---

## Features Overview

### User Features

* User registration (sign up)
* Secure login
* View available items
* View item details
* Purchase items
* Wallet balance management
* Built-in help system

### Admin Features

* Add new items
* Remove items
* Rename items
* Update item price
* Update item stock
* Add multiple items in bulk
* View all users
* Credit user wallets
* Run internal system self-test
* Full activity logging

---

## Roles and Access Control

The system supports **two roles**:

### User

A regular user can:

* Browse items
* Buy items
* Check wallet balance
* Access help documentation

### Admin

The admin has full control over the system:

* Manages inventory
* Manages users
* Controls prices and stock
* Performs batch operations
* Runs internal validation tests

> Admin credentials are defined in the configuration section of the project.

---

## Project Structure

```
wms-cli-python/
│
├── main.py               # Main application entry point
├── data_items.txt        # Persistent storage for items
├── data_users.txt        # Persistent storage for users
├── logs.txt              # System activity log
├── README.md             # Project documentation
```

---

## Data Persistence

This project uses **plain text files** instead of a database to ensure:

* Simplicity
* Portability
* Transparency of data format
* Educational clarity

### Item Storage Format (`data_items.txt`)

```
# name|price|stock
apple|1500|30
banana|800|10
```

### User Storage Format (`data_users.txt`)

```
# username|password|balance
ali|1234|5000
sara|abcd|12000
```

### Log Format (`logs.txt`)

```
time | actor | operation | status | details
2026-01-28 22:10:02 | admin | add | OK | apple price=1500 stock=30
2026-01-28 22:11:10 | ali | buy | OK | apple x2 cost=3000
2026-01-28 22:12:01 | ali | buy | FAIL | insufficient balance
```

---

## Input Validation and Safety

To ensure system stability and security, the following rules are enforced:

* Item names and usernames:

  * No spaces
  * Only English letters, digits, and underscore (`A–Z`, `a–z`, `0–9`, `_`)
* Prices:

  * Must be positive integers
* Stock values:

  * Must be non-negative integers
* Purchase quantity:

  * Must be a positive integer
* Passwords:

  * Minimum length enforced
* Invalid input **never crashes the program**

---

## Logging System

All critical actions are logged, including:

* Successful operations
* Failed operations
* Authentication attempts
* Inventory changes
* Purchases

This provides:

* Traceability
* Debugging capability
* Audit-ready logs
* Strong academic evaluation value

---

## Internal Self-Test (A+ Feature)

Admins can run an internal self-test using:

```
selftest
```

The test validates:

* Duplicate item prevention
* Negative price rejection
* Rename conflict handling

All temporary test data is automatically cleaned up after execution.

---

## How to Run the Project

### Requirements

* Python 3.8 or higher
* No external libraries required

### Run

```bash
python main.py
```

---

## Example Commands

### User

```
show
show apple
buy apple 2
balance
help
exit
```

### Admin

```
add apple 1500 30
stock apple 50
price apple 2000
addbulk orange 1200 10 banana 800 5
users
credit ali 1000
selftest
```

---

## Design Highlights

* Clean separation of concerns
* Object-oriented structure
* Centralized validation
* Robust error handling
* REPL-based interaction loop
* Extendable command dispatcher
* Persistent state management without database

---

## Limitations

* No database backend
* Single-session CLI (no concurrency)
* Plain-text password storage (acceptable for educational use)

---

## Future Improvements

* Password hashing
* Purchase history tracking
* Reporting and analytics
* Database integration
* Role-based permission levels
* Unit testing framework
* REST or GUI interface

---

## Educational Value

This project demonstrates:

* Practical Python programming
* File-based persistence
* CLI design
* Input validation
* Logging and monitoring
* Defensive programming
* Clean architecture principles

---

## License

This project is intended for **educational use only**.
You are free to study, modify, and extend it for learning purposes.

---
