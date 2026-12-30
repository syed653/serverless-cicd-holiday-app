from datetime import date


class FlightRepository:
    def __init__(self, connection):
        self.connection = connection

    def search(self, origin="", destination="", departure_date=None, passengers=1):
        query = """
            SELECT * FROM flights
            WHERE departure_at >= NOW()
              AND seats_available >= %s
              AND (%s = '' OR LOWER(origin) LIKE LOWER(%s) OR LOWER(origin_code) = LOWER(%s))
              AND (%s = '' OR LOWER(destination) LIKE LOWER(%s) OR LOWER(destination_code) = LOWER(%s))
              AND (%s::date IS NULL OR departure_at::date = %s::date)
            ORDER BY departure_at, price
        """
        origin_like = f"%{origin}%"
        destination_like = f"%{destination}%"
        return self.connection.execute(
            query,
            (passengers, origin, origin_like, origin, destination, destination_like,
             destination, departure_date, departure_date),
        ) or []

    def find(self, flight_id):
        rows = self.connection.execute("SELECT * FROM flights WHERE id = %s", (flight_id,))
        return rows[0] if rows else None

    def book(self, flight_id, user_id, passengers):
        """Reserve seats and create a booking atomically."""
        self.connection._check_connection()
        with self.connection.connection.cursor() as cursor:
            cursor.execute(
                """UPDATE flights SET seats_available = seats_available - %s
                   WHERE id = %s AND seats_available >= %s
                   RETURNING price""",
                (passengers, flight_id, passengers),
            )
            row = cursor.fetchone()
            if row is None:
                self.connection.connection.rollback()
                return None
            total_price = row["price"] * passengers
            cursor.execute(
                """INSERT INTO flight_bookings (flight_id, user_id, passengers, total_price)
                   VALUES (%s, %s, %s, %s) RETURNING id""",
                (flight_id, user_id, passengers, total_price),
            )
            booking = cursor.fetchone()
        self.connection.connection.commit()
        return booking["id"]

    def find_bookings_by_user(self, user_id):
        return self.connection.execute(
            """SELECT fb.*, f.flight_number, f.origin, f.origin_code,
                      f.destination, f.destination_code, f.departure_at,
                      f.arrival_at, f.price
               FROM flight_bookings fb JOIN flights f ON f.id = fb.flight_id
               WHERE fb.user_id = %s ORDER BY f.departure_at""",
            (user_id,),
        ) or []
