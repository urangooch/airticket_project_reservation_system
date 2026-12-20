# Air Ticket Reservation System

A Flask and MySQL course project that models how customers, booking agents, and airline staff share a flight reservation system. The same purchase records power three different views of the business, from a customer’s monthly spending to an airline’s most popular destinations.

[View screenshots](project%20screenshots/) · [Explore the database schema](air_ticket_reservation_create_tabels.sql) · [Read the Flask routes](airticket.py)

## What each user can do

| Role | Booking and operations | Reports |
| --- | --- | --- |
| Customer | Search by airport or city and date, book a flight, and review reservations | Track spending by month |
| Booking agent | Book on behalf of customers and review flights | Compare top customers by ticket count and commission |
| Airline staff | View passenger lists, create flights, and update flight status according to permissions | Review monthly sales, recorded flight statuses, top agents, and popular destinations |

## How a booking works

1. The app locks the flight and checks whether the customer already has a ticket for the flight.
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

Use Python 3.11+ and MySQL 8 with InnoDB. From the project root, install the dependencies in a virtual environment.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

For a **new database**, run these commands in the MySQL client from the project root.

```sql
CREATE DATABASE air_ticket_reservation_system;
USE air_ticket_reservation_system;
SOURCE air_ticket_reservation_create_tabels.sql
```

The tables start empty. To try a booking, add an airline, cities, airports, an airplane and an upcoming flight, then register a customer at [localhost:5000](http://localhost:5000) after starting Flask.

Set your local MySQL credentials in the shell. For example, in Bash run

```bash
export DB_USER=your_mysql_user
read -rs -p 'MySQL password: ' DB_PASSWORD
export DB_PASSWORD
python airticket.py
```

- Optional settings include `DB_HOST` (default `localhost`) and `DB_NAME` (default `air_ticket_reservation_system`).
- Set `STAFF_KEY` and `AGENT_KEY` to private registration codes to enable those roles. New staff receive operator permissions. The first administrator needs an admin entry in `staff_permission`.
- Set `SECRET_KEY` to keep sessions across restarts. By default Flask uses a fresh random key each run. Keep credentials outside Git.

**Existing installations** should back up the database before upgrading. Use lowercase table names, widen the password columns in `customer`, `airline_staff`, and `booking_agent` to `VARCHAR(255) NOT NULL`, and enable `AUTO_INCREMENT` on `ticket.ticket_id`. MySQL may require dropping and recreating the referencing purchases foreign key during this change.

## Tests

Run `python -m unittest -v` from the project root. The tests use simulated MySQL connections and require no database credentials.
