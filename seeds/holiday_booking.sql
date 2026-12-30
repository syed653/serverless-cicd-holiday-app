CREATE TABLE IF NOT EXISTS users (
  id BIGSERIAL PRIMARY KEY,
  username TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS spaces (
  id BIGSERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  location TEXT NOT NULL,
  description TEXT NOT NULL,
  price NUMERIC(10,2) NOT NULL CHECK (price > 0),
  user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  available_from DATE NOT NULL,
  available_to DATE NOT NULL CHECK (available_to > available_from),
  capacity INTEGER NOT NULL DEFAULT 2 CHECK (capacity > 0),
  image_url TEXT NOT NULL DEFAULT '',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS bookings (
  id BIGSERIAL PRIMARY KEY,
  space_id BIGINT NOT NULL REFERENCES spaces(id) ON DELETE CASCADE,
  user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  check_in DATE NOT NULL,
  check_out DATE NOT NULL CHECK (check_out > check_in),
  guests INTEGER NOT NULL DEFAULT 1 CHECK (guests > 0),
  status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','confirmed','denied')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS bookings_space_dates_idx ON bookings(space_id, check_in, check_out);

-- Optional demo property. Create a host account first, then replace HOST_USER_ID below.
-- INSERT INTO spaces (name,location,description,price,user_id,available_from,available_to,capacity,image_url)
-- VALUES ('The Fern Cottage','Lake District, Cumbria','A peaceful stone cottage with fell views, a wood burner and walking routes from the door.',145,HOST_USER_ID,'2027-01-01','2027-12-31',4,'https://images.unsplash.com/photo-1449158743715-0a90ebb6d2d8?auto=format&fit=crop&w=1200&q=85');

-- Flight search and booking tables (demo schedules; not live airline inventory).
CREATE TABLE IF NOT EXISTS flights (
  id BIGSERIAL PRIMARY KEY,
  flight_number TEXT NOT NULL UNIQUE,
  origin TEXT NOT NULL,
  origin_code CHAR(3) NOT NULL,
  destination TEXT NOT NULL,
  destination_code CHAR(3) NOT NULL,
  departure_at TIMESTAMPTZ NOT NULL,
  arrival_at TIMESTAMPTZ NOT NULL CHECK (arrival_at > departure_at),
  price NUMERIC(10,2) NOT NULL CHECK (price > 0),
  seats_available INTEGER NOT NULL DEFAULT 0 CHECK (seats_available >= 0),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS flight_bookings (
  id BIGSERIAL PRIMARY KEY,
  flight_id BIGINT NOT NULL REFERENCES flights(id) ON DELETE RESTRICT,
  user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  passengers INTEGER NOT NULL CHECK (passengers BETWEEN 1 AND 9),
  total_price NUMERIC(10,2) NOT NULL CHECK (total_price > 0),
  status TEXT NOT NULL DEFAULT 'confirmed' CHECK (status IN ('confirmed', 'cancelled')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS flights_route_departure_idx
  ON flights(origin_code, destination_code, departure_at);
CREATE INDEX IF NOT EXISTS flight_bookings_user_idx
  ON flight_bookings(user_id, created_at DESC);

-- Illustrative future flights for local development. Prices are demo prices in GBP.
INSERT INTO flights
  (flight_number, origin, origin_code, destination, destination_code, departure_at, arrival_at, price, seats_available)
VALUES
  ('RM101', 'London Gatwick', 'LGW', 'Edinburgh', 'EDI', '2027-01-12 08:15:00+00', '2027-01-12 09:40:00+00', 34.99, 28),
  ('RM102', 'London Gatwick', 'LGW', 'Edinburgh', 'EDI', '2027-01-12 17:30:00+00', '2027-01-12 18:55:00+00', 42.99, 19),
  ('RM203', 'Manchester', 'MAN', 'Amsterdam', 'AMS', '2027-01-14 10:20:00+00', '2027-01-14 12:45:00+00', 49.99, 32),
  ('RM204', 'Manchester', 'MAN', 'Amsterdam', 'AMS', '2027-01-16 07:05:00+00', '2027-01-16 09:30:00+00', 39.99, 14),
  ('RM305', 'Bristol', 'BRS', 'Barcelona', 'BCN', '2027-01-20 11:10:00+00', '2027-01-20 14:20:00+00', 58.99, 25),
  ('RM306', 'Bristol', 'BRS', 'Barcelona', 'BCN', '2027-01-23 15:45:00+00', '2027-01-23 18:55:00+00', 64.99, 21),
  ('RM407', 'London Luton', 'LTN', 'Paris', 'CDG', '2027-02-03 06:50:00+00', '2027-02-03 09:05:00+00', 36.99, 30),
  ('RM408', 'London Luton', 'LTN', 'Paris', 'CDG', '2027-02-03 18:25:00+00', '2027-02-03 20:40:00+00', 45.99, 18),
  ('RM509', 'Edinburgh', 'EDI', 'Dublin', 'DUB', '2027-02-08 09:00:00+00', '2027-02-08 10:10:00+00', 31.99, 22),
  ('RM510', 'Edinburgh', 'EDI', 'Dublin', 'DUB', '2027-02-11 19:15:00+00', '2027-02-11 20:25:00+00', 29.99, 17)
ON CONFLICT (flight_number) DO NOTHING;
