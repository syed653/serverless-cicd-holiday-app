from lib.space import Space

class SpaceRepository:
    def __init__(self, connection): self.connection = connection

    def all(self):
        rows = self.connection.execute("SELECT * FROM spaces ORDER BY created_at DESC")
        return [self._space(row) for row in rows]

    def featured(self):
        rows = self.connection.execute("SELECT * FROM spaces ORDER BY created_at DESC LIMIT 6")
        return [self._space(row) for row in rows]

    def search(self, query="", guests=None):
        sql = "SELECT * FROM spaces WHERE (name ILIKE %s OR location ILIKE %s OR description ILIKE %s)"
        term = f"%{query}%"
        params = [term, term, term]
        if guests:
            sql += " AND capacity >= %s"
            params.append(guests)
        sql += " ORDER BY created_at DESC"
        return [self._space(row) for row in self.connection.execute(sql, tuple(params))]

    def find(self, id):
        rows = self.connection.execute("SELECT * FROM spaces WHERE id=%s", (id,))
        return self._space(rows[0]) if rows else None

    def create(self, space):
        rows = self.connection.execute(
            "INSERT INTO spaces (name, location, description, price, user_id, available_from, available_to, capacity, image_url) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id",
            (space.name, space.location, space.description, space.price, space.user_id,
             space.available_from, space.available_to, space.capacity, space.image_url))
        space.id = rows[0]["id"]
        return space

    @staticmethod
    def _space(row):
        return Space(row["id"], row["name"], row["location"], row["description"], float(row["price"]),
                     row["user_id"], row["available_from"], row["available_to"], row["capacity"], row["image_url"] or "")
