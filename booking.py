"""Reserve a seat using a fresh request connection."""

from mysql.connector import Error


class BookingError(Exception):
    """A booking rejected by a business rule."""


def reserve(db, airline, flight_num, customer, agent=None):
    try:
        with db.cursor() as cursor:
            # Lock before any snapshot reads so concurrent bookings see the latest sale.
            cursor.execute(
                """
                SELECT a.seat_capacity
                FROM flight f JOIN airplane a
                  ON a.id = f.airplane_id AND a.airline_name = f.airline_name
                WHERE f.flight_num = %s AND f.airline_name = %s
                FOR UPDATE
            """,
                (flight_num, airline),
            )
            flight = cursor.fetchone()
            if not flight:
                raise BookingError("Flight not found")

            if agent is not None:
                cursor.execute(
                    """
                    SELECT 1 FROM authorized_by
                    WHERE booking_agent_email = %s AND airline_name = %s
                """,
                    (agent, airline),
                )
                if not cursor.fetchone():
                    raise BookingError("Agent not authorized for this airline")

            cursor.execute(
                """
                SELECT COUNT(*), COUNT(p.customer_email)
                FROM ticket t LEFT JOIN purchases p
                  ON p.ticket_id = t.ticket_id AND p.customer_email = %s
                WHERE t.flight_num = %s AND t.airline_name = %s
            """,
                (customer, flight_num, airline),
            )
            sold, previous = cursor.fetchone()
            if previous:
                raise BookingError("Customer already booked this flight")
            if sold >= flight[0]:
                raise BookingError("Flight full")

            cursor.execute(
                """
                INSERT INTO ticket (airline_name, flight_num) VALUES (%s, %s)
            """,
                (airline, flight_num),
            )
            cursor.execute(
                """
                INSERT INTO purchases
                    (customer_email, booking_agent_email, ticket_id, purchase_date)
                VALUES (%s, %s, %s, CURDATE())
            """,
                (customer, agent, cursor.lastrowid),
            )
        db.commit()
    except (BookingError, Error):
        db.rollback()
        raise
