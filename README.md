# 🏥 HealthCare System

A web-based hospital management system built with **Flask** and **MongoDB**, developed as a Large Data Management / Python project.

The app simulates a small hospital: patients can browse departments and book appointments, doctors manage their schedules, surgeries and rooms, and admins manage users and view reports — all backed by a MongoDB database (with an optional sharded/replicated cluster setup for the large-data-management side of the project).

## Table of Contents

- [Key Features](#key-features)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
  - [1. Install dependencies](#1-install-dependencies)
  - [2. Configure environment variables](#2-configure-environment-variables)
  - [3. Start MongoDB](#3-start-mongodb)
  - [4. Load the sample data](#4-load-the-sample-data)
  - [5. Run the app](#5-run-the-app)
- [Sample Accounts](#sample-accounts)
- [Optional: Sharded MongoDB Cluster](#optional-sharded-mongodb-cluster)
- [Project Structure](#project-structure)

## Key Features

- **Patients** — sign up, log in, and get automatically matched to the next available slot with a specialist (the booking engine scans 60 days of doctor schedules and existing bookings/surgeries to find an open slot)
- **Doctors** — view and sort their appointment schedule, see surgeries and operating room usage, browse hospital room/ER status
- **Admins** — manage user accounts, view role/appointment reports as charts, and a small database control panel
- **5 medical departments** — Cardiology, Neurology, Orthopedics, Dentistry, Pediatrics — each with its own specialists
- News & announcements section, hospital room and emergency room status boards

## Tech Stack

- **Backend:** Python (Flask), PyMongo
- **Database:** MongoDB
- **Frontend:** HTML5, CSS3, vanilla JavaScript
- **Charts:** Matplotlib (rendered server-side for the admin reports page)

## Getting Started

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure environment variables

Copy `.env.example` to `.env` and fill in your own values:

```bash
cp .env.example .env
```

At minimum, set `SECRET_KEY` to a random string:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 3. Start MongoDB

For local development, a plain single-node MongoDB instance is enough — just make sure it's running on the port your `.env` points `MONGO_URI` at (default: `mongodb://localhost:27017/`).

If you want to try the sharded/replicated cluster setup this project was built around (useful for the large-data-management side of the assignment), see [Optional: Sharded MongoDB Cluster](#optional-sharded-mongodb-cluster) below, and point `MONGO_URI` at your `mongos` router instead.

### 4. Load the sample data

The database starts empty. `seed_db.py` loads the sample patients, doctors, appointments, rooms, news and operations from `data/db/*.json`:

```bash
python seed_db.py
```

Run it again with `--drop` any time you want to reset back to the sample data.

### 5. Run the app

```bash
python app.py
```

Visit `http://localhost:5000` (or whatever `FLASK_PORT` you set).

## Sample Accounts

After seeding, you can log in as any patient or doctor in `data/db/users.json` (their real email/password isn't published in this README). To get going quickly, sign up a brand-new patient account from the **Login → Patient → Create account** page — that always works, independent of the seed data.

## Optional: Sharded MongoDB Cluster

The project was originally built against a small MongoDB sharded cluster (3 config servers + 2 shards + a `mongos` router) to demonstrate horizontal scaling and replica sets. This is entirely optional — the app works fine against a single local `mongod`.

1. Create data directories for each node (config servers, shards).
2. Start the config server replica set (3 nodes) and initiate it with `rs.initiate()`.
3. Start the shard replica sets and initiate each one.
4. Start `mongos`, pointing it at the config servers.
5. Through `mongos`, add both shards and enable sharding on `healthcare_db`:

   ```js
   sh.addShard("shard0rep/localhost:2005")
   sh.addShard("shard1rep/localhost:2007")
   sh.enableSharding("healthcare_db")
   sh.shardCollection("healthcare_db.patients", { "_id": "hashed" })
   ```
6. Point `MONGO_URI` in your `.env` at the `mongos` router's address (e.g. `mongodb://localhost:2009/`).

`RunHospitalCluster.bat` automates steps 1–4 on Windows — edit the `BASE_PATH` variable at the top of the script to match your own machine before running it.

## Project Structure

```
app.py              Flask app: routes, auth, booking logic, admin panel
seed_db.py          Loads data/db/*.json into MongoDB
data/db/*.json      Sample data (patients, doctors, appointments, rooms, news, operations)
templates/          Jinja2 templates
static/             CSS, JS, images, icons
```
 
