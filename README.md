# Air Ticket Reservation System

A Flask and MySQL course project that models how customers, booking agents, and airline staff share a flight reservation system. The same purchase records power three different views of the business, from a customer’s monthly spending to an airline’s most popular destinations.

[View screenshots](project%20screenshots/) · [Explore the database schema](air_ticket_reservation_create_tabels.sql) · [Read the Flask routes](airticket.py)

## What each user can do

| Role | Booking and operations | Reports |
| --- | --- | --- |
| Customer | Search by airport or city and date, book a flight, and review reservations | Track spending by month |
| Booking agent | Book on behalf of customers and review flights | Compare top customers by ticket count and commission |
| Airline staff | View passenger lists, create flights, and update flight status according to permissions | Review monthly sales, delays, top agents, and popular destinations |

## How a booking works

1. The app checks whether the customer already has a ticket for the flight.
2. It compares the number of tickets sold with the assigned airplane’s seat capacity.
3. If both checks pass, it creates a ticket and records the purchase.

The **13-table MySQL schema** separates tickets from purchases. A ticket identifies the flight, while the purchase records who bought it, when, and whether an agent handled the booking. An optional agent email lets direct and agent-assisted bookings share one table.

Flights use the composite key `(airline_name, flight_num)`, so two airlines can use the same flight number. A composite foreign key also ties each flight to an airplane belonging to that airline.

## Reporting

The Flask routes use SQL joins and aggregations to answer questions such as these.

- Which customers bought the most tickets in the past six months? Which generated the most commission in the past year?
- How do the top destinations over the past three months compare with those over the past year?
- How many tickets did the airline sell each month?

Agent reports calculate commission as 10% of the flight price.

## Running locally

This database course project uses Python, Flask, Jinja templates, and MySQL. The current repository layout requires a few local adjustments before the first run.

### 1. Install the Python dependencies

From the repository root, preferably in a virtual environment, run

```bash
python -m pip install Flask mysql-connector-python Werkzeug python-dateutil
```

### 2. Create the database

With a local MySQL server running, open the MySQL client from the repository root and run

```sql
CREATE DATABASE air_ticket_reservation_system;
USE air_ticket_reservation_system;
SOURCE air_ticket_reservation_create_tabels.sql
```

The schema mixes table name capitalization, including `Airline` and `airline`. On case-sensitive MySQL installations, use consistent table names in the schema and application queries before importing. The schema creates empty tables, so add sample data to try flight search and reporting.

### 3. Prepare Flask and start the app

- Add `import os` at the top of `airticket.py` so Flask can read the `SECRET_KEY` environment variable.
- Create a `templates/` directory beside `airticket.py` and move the root-level HTML files into it.
- Configure the `mysql.connector.connect(...)` block in your local copy for your MySQL account. Keep credentials out of version control.

Run `python airticket.py` and open [localhost:5000](http://localhost:5000). The app starts in debug mode for local development.
