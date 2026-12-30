from lib.booking import Booking

class BookingRepository:
    def __init__(self, connection): self.connection = connection

    def create(self, booking):
        rows = self.connection.execute(
            "INSERT INTO bookings (space_id,user_id,check_in,check_out,guests,status) VALUES (%s,%s,%s,%s,%s,'pending') RETURNING id",
            (booking.space_id, booking.user_id, booking.check_in, booking.check_out, booking.guests))
        booking.id = rows[0]["id"]
        return booking

    def find(self, id):
        rows = self.connection.execute("SELECT * FROM bookings WHERE id=%s", (id,))
        return self._booking(rows[0]) if rows else None

    def find_by_user(self, user_id):
        rows = self.connection.execute("SELECT * FROM bookings WHERE user_id=%s ORDER BY check_in DESC", (user_id,))
        return [self._booking(r) for r in rows]

    def find_pending_by_owner(self, user_id):
        rows = self.connection.execute(
            "SELECT b.* FROM bookings b JOIN spaces s ON s.id=b.space_id WHERE s.user_id=%s AND b.status='pending' ORDER BY b.check_in", (user_id,))
        return [self._booking(r) for r in rows]

    def is_range_available(self, space_id, check_in, check_out, exclude_id=None):
        sql = "SELECT id FROM bookings WHERE space_id=%s AND status IN ('pending','confirmed') AND check_in < %s AND check_out > %s"
        params = [space_id, check_out, check_in]
        if exclude_id is not None:
            sql += " AND id <> %s"
            params.append(exclude_id)
        return not self.connection.execute(sql, tuple(params))

    def confirmed_ranges(self, space_id):
        rows = self.connection.execute("SELECT check_in,check_out FROM bookings WHERE space_id=%s AND status='confirmed' ORDER BY check_in", (space_id,))
        return rows

    def update_status(self, id, status):
        self.connection.execute("UPDATE bookings SET status=%s WHERE id=%s", (status, id))

    def delete(self, id): self.connection.execute("DELETE FROM bookings WHERE id=%s", (id,))

    @staticmethod
    def _booking(r):
        return Booking(r["id"], r["space_id"], r["user_id"], r["check_in"], r["check_out"], r["guests"], r["status"])
