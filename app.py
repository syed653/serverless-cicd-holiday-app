import os
from datetime import date
from flask import Flask, abort, flash, redirect, render_template, request, session, url_for
from lib.database_connection import get_flask_database_connection
from lib.user import User
from lib.user_repository import UserRepository
from lib.space import Space
from lib.space_repository import SpaceRepository
from lib.booking import Booking
from lib.booking_repository import BookingRepository
from lib.login_required import login_required
from lib.flight_repository import FlightRepository

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-development-secret")


def repositories():
    connection = get_flask_database_connection(app)
    return connection, UserRepository(connection), SpaceRepository(connection), BookingRepository(connection), FlightRepository(connection)


@app.route("/")
@app.route("/index")
def index():
    _, _, spaces, _, _ = repositories()
    return render_template("index.html", spaces=spaces.featured())


@app.route("/spaces")
def get_spaces():
    _, _, repository, _, _ = repositories()
    query = request.args.get("q", "").strip()
    guests = request.args.get("guests", type=int)
    return render_template("spaces/index.html", spaces=repository.search(query, guests), query=query, guests=guests)


@app.route("/spaces/new", methods=["GET"])
@login_required
def new_space():
    return render_template("spaces/new.html")


@app.route("/spaces", methods=["POST"])
@login_required
def create_space():
    _, _, repository, _, _ = repositories()
    try:
        available_from = date.fromisoformat(request.form["available_from"])
        available_to = date.fromisoformat(request.form["available_to"])
        price = float(request.form["price"])
        capacity = int(request.form.get("capacity", 2))
        if available_to <= available_from or price <= 0 or capacity < 1:
            raise ValueError
    except (ValueError, KeyError):
        flash("Please enter valid dates, a positive nightly price and guest capacity.", "error")
        return redirect(url_for("new_space"))
    space = Space(None, request.form["name"].strip(), request.form["location"].strip(),
                  request.form["description"].strip(), price, session["user_id"],
                  available_from, available_to, capacity,
                  request.form.get("image_url", "").strip())
    if not space.name or not space.location or not space.description:
        flash("Please complete all required fields.", "error")
        return redirect(url_for("new_space"))
    repository.create(space)
    flash("Your holiday home is now listed.", "success")
    return redirect(url_for("get_spaces"))


@app.route("/spaces/<int:id>")
def get_space(id):
    _, _, spaces, bookings, _ = repositories()
    space = spaces.find(id)
    if space is None:
        abort(404)
    booked_ranges = bookings.confirmed_ranges(id)
    return render_template("spaces/show.html", space=space, booked_ranges=booked_ranges)


@app.route("/spaces/<int:id>/bookings", methods=["POST"])
@login_required
def create_booking(id):
    _, _, spaces, bookings, _ = repositories()
    space = spaces.find(id)
    if space is None:
        abort(404)
    try:
        check_in = date.fromisoformat(request.form["check_in"])
        check_out = date.fromisoformat(request.form["check_out"])
        guests = int(request.form.get("guests", 1))
        if check_in < date.today() or check_out <= check_in or guests < 1 or guests > space.capacity:
            raise ValueError
        if check_in < space.available_from or check_out > space.available_to:
            raise ValueError
    except (ValueError, KeyError, TypeError):
        flash("Choose valid dates within the property's availability and a valid guest count.", "error")
        return redirect(url_for("get_space", id=id))
    if not bookings.is_range_available(id, check_in, check_out):
        flash("Those dates overlap another booking. Please choose different dates.", "error")
        return redirect(url_for("get_space", id=id))
    bookings.create(Booking(None, id, session["user_id"], check_in, check_out, guests))
    flash("Your booking request has been sent to the host.", "success")
    return redirect(url_for("get_bookings"))


@app.route("/bookings")
@login_required
def get_bookings():
    _, users, spaces, bookings, flights = repositories()
    user_id = session["user_id"]
    my_requests = [{"booking": b, "space": spaces.find(b.space_id)} for b in bookings.find_by_user(user_id)]
    owner_requests = []
    for booking in bookings.find_pending_by_owner(user_id):
        owner_requests.append({"booking": booking, "space": spaces.find(booking.space_id),
                               "requester": users.find(booking.user_id)})
    flight_requests = flights.find_bookings_by_user(user_id)
    return render_template("bookings/index.html", my_requests=my_requests, owner_requests=owner_requests, flight_requests=flight_requests)


@app.route("/bookings/<int:id>/approve", methods=["POST"])
@login_required
def approve_booking(id):
    _, _, spaces, bookings, _ = repositories()
    booking = bookings.find(id)
    if booking is None:
        abort(404)
    space = spaces.find(booking.space_id)
    if space.user_id != session["user_id"]:
        abort(403)
    if not bookings.is_range_available(booking.space_id, booking.check_in, booking.check_out, exclude_id=id):
        flash("This request now overlaps another booking and cannot be confirmed.", "error")
    else:
        bookings.update_status(id, "confirmed")
        flash("Booking confirmed.", "success")
    return redirect(url_for("get_bookings"))


@app.route("/bookings/<int:id>/reject", methods=["POST"])
@login_required
def reject_booking(id):
    _, _, spaces, bookings, _ = repositories()
    booking = bookings.find(id)
    if booking is None:
        abort(404)
    if spaces.find(booking.space_id).user_id != session["user_id"]:
        abort(403)
    bookings.update_status(id, "denied")
    flash("Booking request declined.", "success")
    return redirect(url_for("get_bookings"))


@app.route("/bookings/<int:id>/cancel", methods=["POST"])
@login_required
def cancel_booking(id):
    _, _, _, bookings, _ = repositories()
    booking = bookings.find(id)
    if booking is None:
        abort(404)
    if booking.user_id != session["user_id"]:
        abort(403)
    bookings.delete(id)
    flash("Booking request cancelled.", "success")
    return redirect(url_for("get_bookings"))


@app.route("/flights")
def get_flights():
    _, _, _, _, flights = repositories()
    origin = request.args.get("from", "").strip()
    destination = request.args.get("to", "").strip()
    departure_date = request.args.get("date", "").strip() or None
    passengers = request.args.get("passengers", default=1, type=int)
    if passengers < 1 or passengers > 9:
        passengers = 1
    if departure_date:
        try:
            date.fromisoformat(departure_date)
        except ValueError:
            departure_date = None
    results = flights.search(origin, destination, departure_date, passengers)
    return render_template(
        "flights/index.html", flights=results, origin=origin,
        destination=destination, departure_date=departure_date,
        passengers=passengers,
    )


@app.route("/flights/<int:flight_id>")
def get_flight(flight_id):
    _, _, _, _, flights = repositories()
    flight = flights.find(flight_id)
    if flight is None:
        abort(404)
    return render_template("flights/show.html", flight=flight)


@app.route("/flights/<int:flight_id>/bookings", methods=["POST"])
@login_required
def create_flight_booking(flight_id):
    _, _, _, _, flights = repositories()
    flight = flights.find(flight_id)
    if flight is None:
        abort(404)
    passengers = request.form.get("passengers", type=int)
    if passengers is None or passengers < 1 or passengers > 9:
        flash("Choose between 1 and 9 passengers.", "error")
        return redirect(url_for("get_flight", flight_id=flight_id))
    booking_id = flights.book(flight_id, session["user_id"], passengers)
    if booking_id is None:
        flash("Sorry, there are no longer enough seats on this flight.", "error")
        return redirect(url_for("get_flights"))
    flash("Your flight is booked! This demo does not issue real tickets.", "success")
    return redirect(url_for("get_bookings"))


@app.route("/signup", methods=["GET"])
def get_signup():
    return render_template("signup.html")


@app.route("/users", methods=["POST"])
def create_user():
    _, users, _, _, _ = repositories()
    user = User(None, request.form.get("username", "").strip(), request.form.get("password", ""))
    error = users.create(user)
    if error:
        return render_template("signup.html", error=error), 400
    flash("Account created. You can now log in.", "success")
    return redirect(url_for("get_login_form"))


@app.route("/login", methods=["GET"])
def get_login_form():
    return render_template("login.html")


@app.route("/sessions", methods=["POST"])
def create_session():
    _, users, _, _, _ = repositories()
    user = users.find_by_username(request.form.get("username", "").strip())
    if user and users.verify_password(user, request.form.get("password", "")):
        session.clear()
        session["user_id"] = user.id
        session["username"] = user.username
        return redirect(url_for("get_spaces"))
    return render_template("login.html", error="Incorrect username or password."), 401


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1", port=int(os.environ.get("PORT", 5001)))
