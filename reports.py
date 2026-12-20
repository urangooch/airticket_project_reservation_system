"""Airline-specific reporting queries for the staff dashboard."""


def airline_reports(cursor, airline):
    def sales(columns, filters):
        cursor.execute(
            "SELECT " + columns + """
            FROM purchases p
            JOIN ticket t ON p.ticket_id = t.ticket_id
            JOIN flight f ON t.flight_num = f.flight_num AND t.airline_name = f.airline_name
            JOIN airport a ON f.arrival_airport = a.name
            WHERE t.airline_name = %s
            """ + filters,
            (airline,),
        )
        return cursor.fetchall()

    def destinations(months):
        return sales(
            "a.city_name, COUNT(*) AS sold",
            f"""AND p.purchase_date BETWEEN DATE_SUB(CURDATE(), INTERVAL {months} MONTH)
                AND CURDATE() GROUP BY a.city_name ORDER BY sold DESC, a.city_name LIMIT 3""",
        )

    cursor.execute(
        "SELECT status, COUNT(*) FROM flight WHERE airline_name = %s GROUP BY status",
        (airline,),
    )
    statuses = cursor.fetchall()
    ranking = """AND p.booking_agent_email IS NOT NULL
                 GROUP BY p.booking_agent_email ORDER BY total DESC"""
    return {
        "agents_tickets": sales("p.booking_agent_email, COUNT(*) AS total", ranking),
        "agents_commission": sales(
            "p.booking_agent_email, SUM(f.price) * 0.1 AS total", ranking
        ),
        "top_customer": sales(
            "p.customer_email, COUNT(*) AS total",
            """AND p.purchase_date >= DATE_SUB(CURDATE(), INTERVAL 1 YEAR)
               GROUP BY p.customer_email ORDER BY total DESC, p.customer_email LIMIT 1""",
        ),
        "monthly_tickets": sales(
            "DATE_FORMAT(p.purchase_date, '%Y-%m') AS sale_month, COUNT(*)",
            "GROUP BY sale_month ORDER BY sale_month",
        ),
        "delay_stats": statuses,
        "top_3m": destinations(3),
        "top_1y": destinations(12),
    }
