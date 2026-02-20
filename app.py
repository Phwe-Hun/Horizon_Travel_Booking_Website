# StudentName=Nang Phwe Hleng Hun
# StudentID=24043841




from flask import Flask, request, render_template, flash, redirect, url_for, session, g
from werkzeug.security import generate_password_hash, check_password_hash

import mysql.connector
from db_config import config

app = Flask(__name__)
app.secret_key = 'appflask'  # Make sure to use a strong secret key for production

# MySQL connection setup (without a global connection)
def get_conn():
    return mysql.connector.connect(**config)

# Before each request, set up a connection
@app.before_request
def before_request():
    g.conn = get_conn()
    g.cursor = g.conn.cursor()

# After each request, close the connection and cursor
@app.after_request
def after_request(response):
    g.cursor.close()
    g.conn.close()
    return response

# Admin credentials
admin_email = 'admin@gmail.com'
admin_password = 'admin123'

# Hash the password using Werkzeug
hashed_password = generate_password_hash(admin_password)


@app.route('/')
def home():
    success_message = request.args.get('success')  # Capture success message from URL query
    return render_template('index.html', success=success_message)


@app.route('/flight')
def flight():
    return render_template('flight.html')



@app.route('/booking')  
def booking():
    # Fetch all bookings from the database (or filter for a specific user if needed)
    g.cursor.execute("SELECT * FROM bookings")
    bookings = g.cursor.fetchall()  # This will return a list of tuples

    # Convert tuple results to dictionaries for easier use in the template
    columns = [column[0] for column in g.cursor.description]
    bookings_dict = [dict(zip(columns, booking)) for booking in bookings]

    return render_template('booking.html', bookings=bookings_dict)

@app.route('/cancel_booking/<int:booking_id>', methods=['POST'])
def cancel_booking(booking_id):
    try:
        # Delete the booking from the database
        g.cursor.execute("DELETE FROM bookings WHERE booking_id = %s", (booking_id,))
        g.conn.commit()  # Commit the change to the database
        
        # Show a success message using flash
        flash("Your booking has been successfully cancelled!", "success")
    except mysql.connector.Error as e:
        # Handle any errors that occur during the database operation
        flash(f"An error occurred while cancelling your booking: {e}", "error")
    
    # Redirect back to the booking page
    return redirect(url_for('booking'))







@app.route('/signin', methods=['GET', 'POST'])
def signin():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        try:
            connection = mysql.connector.connect(**config)
            cursor = connection.cursor(dictionary=True)

            query = "SELECT * FROM signup WHERE email = %s"
            cursor.execute(query, (email,))
            user = cursor.fetchone()

            if user and check_password_hash(user['password'], password):
                session['user_id'] = user['user_id']
                session['email'] = user['email']
                cursor.close()
                connection.close()

                if user['email'] == 'admin@gmail.com':
                    return redirect(url_for('admin_dashboard'))
                else:
                    return redirect(url_for('search_flight'))
            else:
                cursor.close()
                connection.close()
                return render_template('signin.html', error="Invalid email or password. Please try again.")

        except mysql.connector.Error as err:
            return render_template('signin.html', error=f"Error: {err}")

    return render_template('signin.html')








@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        # Check if passwords match
        if password != confirm_password:
            return render_template('signup.html', error="Passwords do not match. Please try again.")

        # Hash the password using Werkzeug
        hashed_password = generate_password_hash(password)

        try:
            connection = mysql.connector.connect(**config)
            cursor = connection.cursor()

            # Check if the email already exists
            cursor.execute("SELECT * FROM signup WHERE email = %s", (email,))
            existing_user = cursor.fetchone()
            if existing_user:
                return render_template('signup.html', error="Email already exists. Please log in.")

            # Insert new user
            cursor.execute("INSERT INTO signup (email, password) VALUES (%s, %s)", (email, hashed_password))
            connection.commit()

            return redirect(url_for('signin', success="Account created successfully! Please sign in."))

        except mysql.connector.Error as err:
            return render_template('signup.html', error=f"Error: {err}")

    return render_template('signup.html')



@app.route('/contactus')
def contactus():
    return render_template('contactus.html')

@app.route('/aboutus')
def aboutus():
    return render_template('aboutus.html')



@app.route('/search_flight', methods=['GET', 'POST'])
def search_flight():
    if request.method == 'POST':
        origin = request.form['origin']
        destination = request.form['destination']

        conn = mysql.connector.connect(**config)
        cursor = conn.cursor(dictionary=True)

        query = "SELECT * FROM flights WHERE origin = %s AND destination = %s"
        cursor.execute(query, (origin, destination))
        flight = cursor.fetchone()

        cursor.close()
        conn.close()

        if flight:
            return redirect(url_for('flight_details', journey_id=flight['journey_id']))
        else:
            flash("No flight found for the selected route.")
            return redirect(url_for('home'))
    else:
        # Return to homepage if someone visits the URL directly (GET)
        return redirect(url_for('home'))


@app.route('/flight/<int:journey_id>')
def flight_details(journey_id):
    # Connect to the database
    conn = mysql.connector.connect(**config)
    cursor = conn.cursor(dictionary=True)

    # Query the database for the flight details based on the journey_id
    cursor.execute("SELECT * FROM flights WHERE journey_id = %s", (journey_id,))
    flight = cursor.fetchone()

    cursor.close()
    conn.close()

    # If a flight is found, render the flight details page
    if flight:
        return render_template("flight_details.html", flight=flight)
    else:
        flash("Flight not found.")
        return redirect(url_for('home'))  # Redirect to the home page if flight is not found


@app.route('/booking_details', methods=['POST'])
def booking_details():
    # Continue booking process without checking if the user is signed in
    from_city = request.form.get('from_city')
    to_city = request.form.get('to_city')
    departure = request.form.get('departure')
    arrival = request.form.get('arrival')
    fare = request.form.get('fare')
    journey_id = request.form.get('journey_id')
    name = request.form.get('name')
    email = request.form.get('email')

    return render_template('booking_details.html', 
                           from_city=from_city,
                           to_city=to_city,
                           departure=departure,
                           arrival=arrival,
                           fare=fare,
                           journey_id=journey_id,
                           name=name,
                           email=email)


@app.route('/process_booking', methods=['POST'])
def process_booking():
    try:
        # Extract data from the form
        journey_id = request.form['journey_id']
        name = request.form['name']
        email = request.form['email']
        from_city = request.form['from_city']
        to_city = request.form['to_city']
        departure_time = request.form['departure_time']
        arrival_time = request.form['arrival_time']
        fare = request.form['fare']

        # Access the cursor and connection from g
        cursor = g.cursor
        conn = g.conn

        # Insert the booking into the database
        sql = """
            INSERT INTO bookings (journey_id, name, email, from_city, to_city, departure_time, arrival_time, fare)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (journey_id, name, email, from_city, to_city, departure_time, arrival_time, fare))
        conn.commit()  # Commit the transaction

        # Get the inserted booking ID
        booking_id = cursor.lastrowid

        # Return the payment page with the booking details
        return render_template('payment.html',
            booking_id=booking_id,
            name=name,
            email=email,
            from_city=from_city,
            to_city=to_city,
            departure=departure_time,
            arrival=arrival_time,
            fare=fare
        )

    except Exception as e:
        return f"Error processing the booking: {e}"



@app.route('/confirmation', methods=['POST'])
def confirmation():
    try:
        booking_id = request.form['booking_id']
        payment_method = request.form['payment_method']
        name = request.form['name']
        email = request.form['email']
        from_city = request.form['from_city']
        to_city = request.form['to_city']
        departure = request.form['departure']
        arrival = request.form['arrival']
        fare = request.form['fare']

        # Use connection and cursor from g
        cursor = g.cursor
        conn = g.conn

        cursor.execute("""
            UPDATE bookings
            SET payment_method = %s
            WHERE booking_id = %s
        """, (payment_method, booking_id))

        conn.commit()

        return render_template('confirmation.html',
                               name=name, email=email,
                               from_city=from_city, to_city=to_city,
                               departure=departure, arrival=arrival,
                               fare=fare, payment_method=payment_method)

    except Exception as e:
        return f"Error finalizing the booking: {str(e)}", 400



@app.route('/admin/users')
def manage_users():
    if 'email' not in session or session['email'] != 'admin@gmail.com':
        return redirect(url_for('signin'))

    try:
        # Connect to the database
        connection = mysql.connector.connect(**config)
        cursor = connection.cursor(dictionary=True)

        # Fetch user details from the signup table
        cursor.execute("SELECT user_id, email FROM signup ORDER BY user_id ASC")
        users = cursor.fetchall()

        cursor.close()
        connection.close()

        # Render the template with the user data
        return render_template('admin_dashboard.html', section='users', users=users)

    except mysql.connector.Error as err:
        # Handle database error
        return f"Database error: {err}"



@app.route('/admin/_user/<int:user_id>', methods=['GET', 'POST'])
def admin_edit_user(user_id):
    if 'email' not in session or session['email'] != 'admin@gmail.com':
        return redirect(url_for('signin'))

    conn = get_conn()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        email = request.form['email']
        new_password = request.form['password']

        if new_password:
            hashed = generate_password_hash(new_password)
            cursor.execute(
                "UPDATE signup SET email = %s, password = %s WHERE user_id = %s",
                (email, hashed, user_id)
            )
        else:
            cursor.execute(
                "UPDATE signup SET email = %s WHERE user_id = %s",
                (email, user_id)
            )

        conn.commit()
        cursor.close()
        return redirect(url_for('manage_users'))

    # GET method
    cursor.execute("SELECT * FROM signup WHERE user_id = %s", (user_id,))
    user = cursor.fetchone()
    cursor.close()

    return render_template('admin_dashboard.html', section='edit_user', user=user)




@app.route('/admin/delete_user/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    if 'email' not in session or session['email'] != 'admin@gmail.com':
        return redirect(url_for('signin'))

    try:
        connection = mysql.connector.connect(**config)
        cursor = connection.cursor()

        # Delete the user
        cursor.execute("DELETE FROM signup WHERE user_id = %s", (user_id,))
        connection.commit()
        cursor.close()
        connection.close()

        return redirect(url_for('manage_users'))

    except mysql.connector.Error as err:
        return f"Error: {err}"


@app.route('/admin/manage_journeys')
def manage_journeys():
    if 'email' not in session or session['email'] != 'admin@gmail.com':
        return redirect(url_for('signin'))

    conn = get_conn()
    cursor = conn.cursor(dictionary=True)

    # Fetch all journeys ordered by journey_id
    cursor.execute("SELECT * FROM flights ORDER BY journey_id ASC")
    journeys = cursor.fetchall()

    cursor.close()

    return render_template('admin_dashboard.html', section='manage_journeys', journeys=journeys)


@app.route('/admin/edit_journey/<int:journey_id>', methods=['GET', 'POST'])
def edit_journey(journey_id):
    if 'email' not in session or session['email'] != 'admin@gmail.com':
        return redirect(url_for('signin'))

    conn = get_conn()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        # Collect the updated information from the form
        origin = request.form['origin']
        destination = request.form['destination']
        departure_time = request.form['departure_time']
        arrival_time = request.form['arrival_time']
        price = request.form['price']
        airline = request.form['airline']

        # Update the journey in the database
        cursor.execute("""
            UPDATE flights 
            SET origin = %s, destination = %s, departure_time = %s, arrival_time = %s, price = %s, airline = %s 
            WHERE journey_id = %s
        """, (origin, destination, departure_time, arrival_time, price, airline, journey_id))

        conn.commit()
        cursor.close()

        return redirect(url_for('manage_journeys'))

    # GET method to fetch the current details of the journey
    cursor.execute("SELECT * FROM flights WHERE journey_id = %s", (journey_id,))
    journey = cursor.fetchone()
    cursor.close()

    return render_template('admin_dashboard.html', section='edit_journey', journey=journey)






@app.route('/admin/manage_bookings')
def manage_bookings():
    if 'email' not in session or session['email'] != 'admin@gmail.com':
        return redirect(url_for('signin'))

    conn = get_conn()
    cursor = conn.cursor(dictionary=True)

    # Fetch all bookings ordered by booking_id
    cursor.execute("SELECT booking_id, name, email, from_city, to_city, booking_time FROM bookings ORDER BY booking_id ASC")
    bookings = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template('admin_dashboard.html', section='manage_bookings', bookings=bookings)


@app.route('/admin/bookings/edit/<int:booking_id>', methods=['GET', 'POST'])
def edit_booking(booking_id):
    if 'email' not in session or session['email'] != 'admin@gmail.com':
        return redirect(url_for('signin'))

    conn = get_conn()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT booking_id, name, email, from_city, to_city, booking_time FROM bookings WHERE booking_id = %s", (booking_id,))
    booking = cursor.fetchone()

    if request.method == 'POST':
        # Update the booking in the database
        name = request.form['name']
        email = request.form['email']
        from_city = request.form['from_city']
        to_city = request.form['to_city']

        cursor.execute("""
            UPDATE bookings
            SET name = %s, email = %s, from_city = %s, to_city = %s
            WHERE booking_id = %s
        """, (name, email, from_city, to_city, booking_id))

        conn.commit()
        cursor.close()
        conn.close()

        return redirect(url_for('manage_bookings'))

    cursor.close()
    conn.close()

    return render_template('edit_booking.html', booking=booking)


@app.route('/admin/bookings/delete/<int:booking_id>', methods=['POST'])
def delete_booking(booking_id):
    if 'email' not in session or session['email'] != 'admin@gmail.com':
        return redirect(url_for('signin'))

    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM bookings WHERE booking_id = %s", (booking_id,))
    conn.commit()
    cursor.close()

    return redirect(url_for('manage_bookings'))



@app.route('/admin/dashboard')
def admin_dashboard():
    if 'email' not in session or session['email'] != 'admin@gmail.com':
        return redirect(url_for('signin'))

    try:
        connection = mysql.connector.connect(**config)
        cursor = connection.cursor(dictionary=True)

        # Fetch number of registered users
        cursor.execute("SELECT COUNT(*) AS total_users FROM signup")
        total_users = cursor.fetchone()['total_users']

        # Fetch number of total bookings
        cursor.execute("SELECT COUNT(*) AS total_bookings FROM bookings")
        total_bookings = cursor.fetchone()['total_bookings']

        # Set total_journeys to 21
        total_journeys = 21

        # Fetch total sales (revenue)
        cursor.execute("""
            SELECT COUNT(*) AS total_bookings, SUM(COALESCE(fare, 0)) AS total_sales
            FROM bookings
        """)
        result = cursor.fetchone()
        total_sales = result['total_sales']

        cursor.close()
        connection.close()

        return render_template(
            'admin_dashboard.html',
            section='overview',
            total_users=total_users,
            total_bookings=total_bookings,
            total_journeys=total_journeys,
            total_sales=total_sales
        )

    except mysql.connector.Error as err:
        return f"Database error: {err}"








@app.route('/admin/reports', methods=['GET'])
def view_reports():
    if 'email' not in session or session['email'] != 'admin@gmail.com':
        return redirect(url_for('signin'))

    try:
        # Connect to the database
        connection = mysql.connector.connect(**config)
        cursor = connection.cursor(dictionary=True)

        # Query to calculate total bookings and total sales
        cursor.execute("""
            SELECT COUNT(*) AS total_bookings, SUM(COALESCE(fare, 0)) AS total_sales
            FROM bookings
        """)

        report_data = cursor.fetchone()

        cursor.close()
        connection.close()

        # Check if report data is available
        if report_data:
            return render_template('report.html', report_data=report_data)

        return render_template('report.html', error="No data found for the report.")

    except mysql.connector.Error as err:
        return render_template('report.html', error=f"Database error: {err}")






@app.route('/admin_logout')
def admin_logout():
    session.clear()  # This will remove all session variables
    print(session)  # This should print '{}' if the session was cleared
    return redirect(url_for('home'))  # Redirect to the home page



if __name__ == '__main__':
    print(app.url_map)
    app.run(debug=True)
