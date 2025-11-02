/*
/home/audd/Downloads/TSKS33/TSKS33/TSKS33-sandbox/tddd37_db/lab4C.sql
*/

/* SIGNAL SQLSTATE 'error_code' SET MESSAGE_TEXT = 'error_message'; */

DROP DATABASE IF EXISTS tddd37_lab4;
CREATE DATABASE tddd37_lab4;
USE tddd37_lab4;

/* SET FOREIGN KEY_CHECKS=0; DROP TABLE XXX; SET FOREIGN KEY_CHECKS=1; */

/* Setup Tables */

CREATE TABLE Airports (
    AirportCode VARCHAR(3) NOT NULL,
    AirportName VARCHAR(30) NOT NULL,
    Country VARCHAR(30) NOT NULL,
    CONSTRAINT PK_Airports PRIMARY KEY (AirportCode)
);

CREATE TABLE Routes (
    RouteID INT NOT NULL AUTO_INCREMENT,
    RoutePrice DOUBLE NOT NULL,
    RouteYear INT NOT NULL,
    DepartureAirport VARCHAR(3) NOT NULL,
    DestinationAirport VARCHAR(3) NOT NULL,
    CONSTRAINT PK_Routes PRIMARY KEY (RouteID),
    CONSTRAINT FK_Routes_DepartureAirport FOREIGN KEY (DepartureAirport) REFERENCES Airports(AirportCode),
    CONSTRAINT FK_Routes_DestinationAirport FOREIGN KEY (DestinationAirport) REFERENCES Airports(AirportCode),
    CONSTRAINT UNIQUE_Year_Route UNIQUE KEY (RouteYear, DepartureAirport, DestinationAirport), /* for MySQL, can just "UNIQUE" without the "UNIQUE KEY" */
    CONSTRAINT UNIQUE KEY `Routes_Unique_Schedule_Sets` (RoutePrice, RouteYear, DepartureAirport, DestinationAirport)
);

CREATE TABLE WeeklySchedule (
    ScheduleFlightID INT NOT NULL AUTO_INCREMENT,
    RouteID INT NOT NULL,
    /*DayOfWeek ENUM("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday") NOT NULL,*/
    DayOfWeek VARCHAR(10) NOT NULL,
    DepartureTime TIME NOT NULL,
    CONSTRAINT PK_WeeklySchedule PRIMARY KEY (ScheduleFlightID),
    CONSTRAINT FK_WeeklySchedule_RouteID FOREIGN KEY (RouteID) REFERENCES Routes(RouteID),
    UNIQUE KEY `WeeklySchedule_Unique_Schedule_Sets` (RouteID, DayOfWeek, DepartureTime)
);

CREATE TABLE Flights (
    FlightNumber INT NOT NULL AUTO_INCREMENT,
    ScheduleFlightID INT NOT NULL,
    Week INT NOT NULL,
    /*DayOfWeek ENUM("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday") NOT NULL,*/
    CONSTRAINT PK_Flights PRIMARY KEY (FlightNumber),
    CONSTRAINT FK_Flights_ScheduleFlightID FOREIGN KEY (ScheduleFlightID) REFERENCES WeeklySchedule(ScheduleFlightID),
    CONSTRAINT Flights_Unique_Schedule_Sets UNIQUE KEY (ScheduleFlightID, Week)
);

CREATE TABLE PriceScheme (
    Year INT NOT NULL,
    DayOfWeek VARCHAR(10) NOT NULL,
    PriceFactor DOUBLE NOT NULL,
    CONSTRAINT PK_PriceScheme PRIMARY KEY (Year, DayOfWeek)
);

CREATE TABLE Passengers (
    PassportNumber INT NOT NULL,
    Name VARCHAR(30),
    CONSTRAINT PK_Passengers PRIMARY KEY (PassportNumber)
);

CREATE TABLE ContactPassengerInfo (
    PassportNumber INT NOT NULL,
    PhoneNumber BIGINT NOT NULL,
    Email VARCHAR(30) NOT NULL,
    CONSTRAINT PK_ContactPassengerInfo PRIMARY KEY (PassportNumber),
    CONSTRAINT FK_ContactPassengerInfo_PassportNumber FOREIGN KEY (PassportNumber) REFERENCES Passengers(PassportNumber)
);

CREATE TABLE PaymentInfo (
    PaymentInfoID INT NOT NULL AUTO_INCREMENT,
    CardHolderName VARCHAR(30) NOT NULL,
    CardNumber BIGINT NOT NULL,
    BookingPrice INT NOT NULL,
    CONSTRAINT PK_PaymentInfo PRIMARY KEY (PaymentInfoID)
);

CREATE TABLE BookedPassengers (
    FlightNumber INT NOT NULL,
    PassportNumber INT NOT NULL,
    TicketNumber VARCHAR(30) NOT NULL,
    ContactPassenger INT NOT NULL,
    PaymentInfoID INT NOT NULL,
    CONSTRAINT PK_BookedPassengers PRIMARY KEY (FlightNumber, PassportNumber),
    CONSTRAINT FK_BookedPassengers_ContactPassenger FOREIGN KEY (ContactPassenger) REFERENCES ContactPassengerInfo(PassportNumber),
    CONSTRAINT FK_BookedPassengers_PaymentInfoID FOREIGN KEY (PaymentInfoID) REFERENCES PaymentInfo(PaymentInfoID)
);

CREATE TABLE ReservedPassengers (
    FlightNumber INT NOT NULL,
    PassportNumber INT NOT NULL,
    ReservationNumber INT NOT NULL,
    ContactPassenger INT,
    CONSTRAINT PK_ReservedPassengers PRIMARY KEY (FlightNumber, PassportNumber),
    CONSTRAINT FK_ReservedPassengers_FlightNumber FOREIGN KEY (FlightNumber) REFERENCES Flights(FlightNumber),
    CONSTRAINT FK_ReservedPassengers_PassportNumber FOREIGN KEY (PassportNumber) REFERENCES Passengers(PassportNumber),
    CONSTRAINT FK_ReservedPassengers_ContactPassenger FOREIGN KEY (ContactPassenger) REFERENCES ContactPassengerInfo(PassportNumber)
);

\#

DELIMITER //
CREATE PROCEDURE SetUpNullPassengers()
BEGIN
DECLARE passengers_null_seats INT;
SET passengers_null_seats = -1;
passengers_null_seats_loop: LOOP
    INSERT INTO Passengers (PassportNumber, Name) VALUES (passengers_null_seats, NULL);
    SET passengers_null_seats = passengers_null_seats - 1;
    IF passengers_null_seats = -41 THEN
        LEAVE passengers_null_seats_loop;
    END IF;
END LOOP passengers_null_seats_loop;
END;//
DELIMITER ;
CALL SetUpNullPassengers();

/* Question 3 (Write Procedures) */

/*
From a and b, can tell that the year having same string for variable and column is ok? maybe because got the () and know its referencing within the table? idk but for this at least is ok for same string but better not for others and even this type in the future!!
*/

/* a */
DELIMITER //
CREATE PROCEDURE addYear(IN year INT, IN factor DOUBLE)
BEGIN
INSERT INTO PriceScheme (PriceScheme.Year, DayOfWeek, PriceFactor) VALUES (year, "YEAR", factor);
END;//
DELIMITER ;

/* b */
DELIMITER //
CREATE PROCEDURE addDay(IN year INT, IN day VARCHAR(30), IN factor DOUBLE)
BEGIN
INSERT INTO PriceScheme (Year, DayOfWeek, PriceFactor) VALUES (year, day, factor);
END;//
DELIMITER ;

/* c */
DELIMITER //
CREATE PROCEDURE addDestination(IN airport_code VARCHAR(3), IN name VARCHAR(30), IN country VARCHAR(30))
BEGIN
INSERT INTO Airports (AirportCode, AirportName, Country) VALUES (airport_code, name, country);
END;//
DELIMITER ;

/* d */
DELIMITER //
CREATE PROCEDURE addRoute(IN departure_airport_code VARCHAR(3), IN arrival_airport_code VARCHAR(3), IN year INT, IN routeprice DOUBLE)
BEGIN
INSERT INTO Routes (RoutePrice, RouteYear, DepartureAirport, DestinationAirport) VALUES (routeprice, year, departure_airport_code, arrival_airport_code); /* Since there is AUTO_INCREMENT, even if i dont specify RouteID, it will start from 1 when empty and auto increment by 1 (default) */
END;//
DELIMITER ;

/* e */
DELIMITER //
CREATE PROCEDURE addFlight(IN departure_airport_code VARCHAR(3), IN arrival_airport_code VARCHAR(3), IN year INT, IN day VARCHAR(10), IN departure_time TIME)
BEGIN
DECLARE route_id INT;
DECLARE schedule_flight_id INT;
DECLARE week_num INT;
SELECT RouteID INTO route_id FROM Routes WHERE ((RouteYear = year) AND (DepartureAirport = departure_airport_code) AND (DestinationAirport = arrival_airport_code));
INSERT INTO WeeklySchedule (RouteID, DayOfWeek, DepartureTime) VALUES (route_id, day, departure_time);
SELECT ScheduleFlightID INTO schedule_flight_id FROM WeeklySchedule WHERE ((RouteID = route_id) AND (DayOfWeek = day) AND (DepartureTime = departure_time));
    SET week_num = 1;
    repeat52_year: LOOP
        INSERT INTO Flights (ScheduleFlightID, Week) VALUES (schedule_flight_id, week_num);
        SET week_num = week_num + 1;
        IF week_num = 53 THEN
            LEAVE repeat52_year;
        END IF;
    END LOOP repeat52_year;
END;//
DELIMITER ;

/* Question 4 (Write Functions) */

/* a */
DELIMITER //
CREATE FUNCTION calculateFreeSeats(flightnumber INT)
    RETURNS INT
    READS SQL DATA
BEGIN
DECLARE occupied_seats INT;
/*
"SELECT COUNT(*) INTO occupied_seats FROM BookedPassengers WHERE BookedPassengers.FlightNumber = flightnumber;"
need the above format, specifically "BookedPassengers WHERE BookedPassengers.FlightNumber = flightnumber"
since, if not done so, then if "BookedPassengers WHERE FlightNumber = flightnumber"
will have error of conflicting same name and end up being "WHERE TRUE", and match everything
since MySQL is not case sensitive (i think?), at least not here!! so need specify here!!
*/
SELECT COUNT(*) INTO occupied_seats FROM BookedPassengers WHERE BookedPassengers.FlightNumber = flightnumber;
RETURN (40-occupied_seats);
END;//
DELIMITER ;

/* b */
DELIMITER //
CREATE FUNCTION calculatePrice(flightnumber INT)
    RETURNS DOUBLE
    READS SQL DATA
BEGIN

DECLARE route_id INT;
DECLARE flight_day VARCHAR(10);
DECLARE flight_year INT;
DECLARE day_price DOUBLE;
DECLARE year_price DOUBLE; /* profit factor i assume! */

SELECT RouteID, DayOfWeek 
INTO route_id, flight_day
FROM WeeklySchedule 
WHERE ScheduleFlightID = (
    SELECT ScheduleFlightID
    FROM Flights
    WHERE Flights.FlightNumber = flightnumber /* same as above, need to specify FlightNumber from where (which table and etc!!!) */
);
SELECT RouteYear
INTO flight_year
FROM Routes
WHERE RouteID = route_id;

SELECT PriceFactor
INTO day_price
FROM PriceScheme
WHERE Year = flight_year
AND DayOfWeek = flight_day;

SELECT PriceFactor
INTO year_price
FROM PriceScheme
WHERE Year = flight_year
AND DayOfWeek = "YEAR";
/* maybe need have check for if there is even a price for the pricescheme variables chosen!! */
RETURN ((SELECT RoutePrice FROM Routes WHERE RouteID = route_id) * day_price * ((40-(calculateFreeSeats(flightnumber))+1)/40) * year_price);
/* tp = rp * wkdayfactor * (bkpass+1)/40 * profitfctor */
END;//
DELIMITER ;


/* Question 5 (Write Trigger) */

DELIMITER //
CREATE TRIGGER ObtainTicketNumber
BEFORE INSERT ON BookedPassengers
FOR EACH ROW
BEGIN 
IF ((FLOOR(LOG10(NEW.TicketNumber))+1) = 7) THEN /* Always happens actually but this can stay here i guess */
    SET NEW.TicketNumber = (NEW.TicketNumber*100)+(41-calculateFreeSeats(NEW.FlightNumber));
END IF;
END //
DELIMITER ;

/* OR
CREATE TRIGGER ObtainTicketNumber
BEFORE INSERT ON ReservedPassengers
FOR EACH ROW
SET NEW.ReservationNumber = (NEW.ReservationNumber*100)+(41-calculateFreeSeats(NEW.FlightNumber));
*/

/* Question 6 (Write Procedures for Reservations) */

/* a */

DELIMITER //
CREATE PROCEDURE addReservation(IN departure_airport_code VARCHAR(3), IN arrival_airport_code VARCHAR(3), IN year INT, IN week INT, IN day VARCHAR(10), IN time TIME, IN number_of_passengers INT, OUT output_reservation_nr INT)
addReservation_Procedure_Body_Label: BEGIN
DECLARE flight_route_id INT;
DECLARE flight_schedule_id INT;
DECLARE flight_number INT;
DECLARE reservation_passenger_no INT;
DECLARE temporary_passport_number INT;
SET flight_number = NULL;
/* Check for existence of such a Flight */
SELECT RouteID INTO flight_route_id FROM Routes WHERE ((DepartureAirport = departure_airport_code) AND (DestinationAirport = arrival_airport_code) AND (RouteYear = year));
SELECT ScheduleFlightID INTO flight_schedule_id FROM WeeklySchedule WHERE ((RouteID = flight_route_id) AND (DayOfWeek = day) AND (DepartureTime = time));
SELECT FlightNumber INTO flight_number FROM Flights WHERE ((ScheduleFlightID = flight_schedule_id) AND (Flights.Week = week));
IF (flight_number IS NULL) THEN
    SELECT "There exist no flight for the given route, date and time";
    LEAVE addReservation_Procedure_Body_Label;
END IF;
/* Check for sufficient seats */
IF (calculateFreeSeats(flight_number) < number_of_passengers) THEN
    SELECT "There are not enough seats available on the chosen flight";
    LEAVE addReservation_Procedure_Body_Label;
END IF;
/* Pass the aboves so create this reservation */

/* Obtain a unique unused 7 digit reservation number first! */
SET output_reservation_nr = LPAD(FLOOR(RAND() * 9000000) + 1000000, 7, '0');
ensure_unique_reservation_number: WHILE ((SELECT COUNT(*) FROM ReservedPassengers WHERE ReservationNumber = output_reservation_nr) = 1) DO
    SET output_reservation_nr = LPAD(FLOOR(RAND() * 9000000) + 1000000, 7, '0');
END WHILE ensure_unique_reservation_number;

SET reservation_passenger_no = -1;
SET temporary_passport_number = -1;
repeat_substitute_reservations: LOOP
    /* SELECT reservation_passenger_no, -(number_of_passengers+1); */
    ensure_unique_temp_passport_number: WHILE ((SELECT COUNT(*) FROM ReservedPassengers WHERE FlightNumber = flight_number AND PassportNumber = temporary_passport_number) = 1) DO
        SET temporary_passport_number = temporary_passport_number -1;
    END WHILE ensure_unique_temp_passport_number;
    INSERT INTO ReservedPassengers (FlightNumber, PassportNumber, ReservationNumber, ContactPassenger) VALUES (flight_number, temporary_passport_number, output_reservation_nr, NULL);
    SET reservation_passenger_no = reservation_passenger_no - 1;
    IF reservation_passenger_no = -(number_of_passengers+1) THEN
        LEAVE repeat_substitute_reservations;
    END IF;
END LOOP repeat_substitute_reservations;

END;//
DELIMITER ;

/* b */
DELIMITER //
CREATE PROCEDURE addPassenger(IN reservation_nr INT, IN passport_number INT, IN name VARCHAR(30))
addPassenger_Procedure_Body_Label: BEGIN
/* Check to ensure that such a reservation even exists to proceed */
IF ((SELECT COUNT(*) FROM ReservedPassengers WHERE ReservationNumber = reservation_nr) = 0) THEN
    /* Check if booking is paid, then no more passengers can be added or changed(?) */
    IF ((SELECT COUNT(*) FROM BookedPassengers WHERE FLOOR(TicketNumber/100) = reservation_nr) != 0) THEN
        SELECT "The booking has already been payed and no futher passengers can be added";
        LEAVE addPassenger_Procedure_Body_Label;
    END IF;
    SELECT "The given reservation number does not exist";
    LEAVE addPassenger_Procedure_Body_Label;
END IF;

/* Check if Passenger exists in Database and add if not in Database yet!! */
IF ((SELECT COUNT(*) FROM Passengers WHERE PassportNumber = passport_number) = 0) THEN
    INSERT INTO Passengers VALUES (passport_number, name);
END IF;
/* Should have Passenger in the Passengers Table now */

/* Add more than reservation indicated number */
IF ((SELECT COUNT(*) FROM ReservedPassengers WHERE ReservationNumber = reservation_nr AND PassportNumber < 0) < 1) THEN
    INSERT INTO ReservedPassengers
    SELECT FlightNumber, passport_number, ReservationNumber, ContactPassenger
    FROM ReservedPassengers
    WHERE ReservationNumber = reservation_nr
    LIMIT 1;
    LEAVE addPassenger_Procedure_Body_Label;
END IF;
/* Add within reservation indicated number */
UPDATE ReservedPassengers
SET PassportNumber = passport_number
WHERE ReservationNumber = reservation_nr
AND PassportNumber < 0 /* May need to check if this reservtion still got any more seats left at the front before adding passenger info to db and etc!! */
LIMIT 1; /* Only fill one of the negative PassportNumber(empty) slots */
END;//
DELIMITER ;

/* c */
DELIMITER //
CREATE PROCEDURE addContact(IN reservation_nr INT, IN passport_number INT, IN email VARCHAR(30), IN phone BIGINT)
addContact_Procedure_Body_Label: BEGIN
/* Check to ensure that such a reservation even exists to proceed */
IF ((SELECT COUNT(*) FROM ReservedPassengers WHERE ReservationNumber = reservation_nr) = 0) THEN
    SELECT "The given reservation number does not exist";
    LEAVE addContact_Procedure_Body_Label;
END IF;
/* Check if is part of the Reservation */
IF ((SELECT COUNT(*) FROM ReservedPassengers WHERE PassportNumber = passport_number AND ReservationNumber = reservation_nr) = 0) THEN
    SELECT "The person is not a passenger of the reservation";
    LEAVE addContact_Procedure_Body_Label;
END IF;
/* Add Passenger in Reservation as Contact */
IF ((SELECT COUNT(*) FROM ContactPassengerInfo WHERE PassportNumber = passport_number) = 0) THEN
    INSERT INTO ContactPassengerInfo VALUES (passport_number, phone, email); /* Assuming a single person(passport num) does not have multiple phone_num or emails!! */
END IF;
/* Update ReservedPassengers ContactPassenger for all rows with this reservation number */
UPDATE ReservedPassengers
SET ContactPassenger = passport_number
WHERE ReservationNumber = reservation_nr;
END;//
DELIMITER ;

/* d */
DELIMITER //
CREATE PROCEDURE addPayment(IN reservation_nr INT, IN cardholder_name VARCHAR(30), IN credit_card_number BIGINT)
addPayment_Procedure_Body_Label: BEGIN
DECLARE payment_info_id INT;
DECLARE flight_number INT;
DECLARE number_seats INT;
/* Check to ensure that such a reservation even exists to proceed */
IF ((SELECT COUNT(*) FROM ReservedPassengers WHERE ReservationNumber = reservation_nr) = 0) THEN /* Check if any passengers not filled in yet? need?? */
    SELECT "The given reservation number does not exist";
    LEAVE addPayment_Procedure_Body_Label;
END IF;
/* Check if reservation has a contact yet */
IF ((SELECT ContactPassenger FROM ReservedPassengers WHERE ReservationNumber = reservation_nr LIMIT 1) IS NULL) THEN
    SELECT "The reservation has no contact yet";
    LEAVE addPayment_Procedure_Body_Label;
END IF;
/* Check against overbooking */
SELECT FlightNumber INTO flight_number FROM ReservedPassengers WHERE ReservationNumber = reservation_nr LIMIT 1;
SELECT COUNT(*) INTO number_seats FROM ReservedPassengers WHERE ReservationNumber = reservation_nr AND PassportNumber > 0;
IF (calculateFreeSeats(flight_number) < number_seats) THEN
    SELECT "There are not enough seats available on the flight anymore, deleting reservation";
    DELETE FROM ReservedPassengers WHERE ReservationNumber = reservation_nr;
    LEAVE addPayment_Procedure_Body_Label;
END IF;

/*
Check if Reservation is already paid (IDK IF NEED??)
INSERT INTO ContactPassengerInfo VALUES (passport_number, phone, email); Assuming a single person(passport num) does not have multiple phone_num or emails!!
*/

/* 10c overbooking */
SELECT SLEEP(5);

/* Add Payment Details into PaymentInfo */
SELECT COUNT(*)+1 INTO payment_info_id FROM PaymentInfo; /* Due to the BookingPrice, thats why even if same card person, need multiple rows... haizzz */
INSERT INTO PaymentInfo VALUES (payment_info_id, cardholder_name, credit_card_number, (calculatePrice(flight_number)*number_seats));
/* Add Passengers to BookedPassengers Since All the above fits and now paid, but what if all passengers not filled? just dont care??? based on test 12, i think so?? */
INSERT INTO BookedPassengers
SELECT FlightNumber, PassportNumber, ReservationNumber, ContactPassenger, payment_info_id
FROM ReservedPassengers
WHERE ReservationNumber = reservation_nr
AND PassportNumber > 0; /* Only those passengers who info got added into reservation */

/* Removal from ReservedPassengers? may not be need?? */
DELETE FROM ReservedPassengers WHERE ReservationNumber = reservation_nr;

END;//
DELIMITER ;

/* Question 7 (Create View) */
CREATE VIEW allFlights AS
SELECT routez.departure_city_name AS departure_city_name, routez.destination_city_name AS destination_city_name, WS.DepartureTime AS departure_time, WS.DayOfWeek AS departure_day, Fs.Week AS departure_week, routez.routez_year AS departure_year, calculateFreeSeats(Fs.FlightNumber) AS nr_of_free_seats, ROUND(calculatePrice(Fs.FlightNumber), 3) AS current_price_per_seat
FROM (SELECT route_info.RouteID AS routez_id, route_info.RouteYear AS routez_year, start_A.AirportName AS departure_city_name, end_A.AirportName AS destination_city_name FROM Routes route_info
    JOIN Airports start_A ON route_info.DepartureAirport = start_A.AirportCode
    JOIN Airports end_A ON route_info.DestinationAirport = end_A.AirportCode) routez
JOIN WeeklySchedule WS ON WS.RouteID = routez.routez_id
JOIN Flights Fs ON Fs.ScheduleFlightID = WS.ScheduleFlightID;

/*
SELECT route_info.RouteID AS routez_id, route_info.RouteYear AS routez_year, start_A.Country AS departure_city_name, end_A.Country AS destination_city_name FROM Routes route_info
JOIN Airports start_A ON route_info.DepartureAirport = start_A.AirportCode
JOIN Airports end_A ON route_info.DestinationAirport = end_A.AirportCode;
*/

/* Question 8 (Theory) */

/* a */
/*
I would implement salted hashing so that even if the database is compromised, the credit card number would still be unobtainable since hashing is a one way function.
*/

/* b */
/*
This abstraction allows the procedures to be used repeatedly and simply, thus saving effort when using it multiple times.
Writing the functions in the front end would expose some parts of the database like perhaps its implementation to the outside and is unrecommended, along with the fact that it will use slightly more bandwidth because of the slightly more information being passed during the calling of these functions.
This also decouples the front end site and back end database so that these procedures can be used easily when the front end site is changed or anything happens to it, splitting the burdens responsibly between the front end and back end.
*/

/* Question 9 (Concurrency Test/Theory) */

/* b */
/*
The reservation call made in session A will be not be visible in session B since "START TRANSACTION;" was used, the transaction has to be committed for it to be truly in the database and visible in other sessions, else it will only just be visible in session A.
*/

/* c */
/*
When trying to modify the reservation from A in B, the terminal will wait for a duration and if nothing is done, it will return "ERROR 1205 (HY000): Lock wait timeout exceeded; try restarting transaction".
Because session A interacted with the ReservedPassengers table first, as such, it has locked the table from write modifications. As such, when B tries to access and modify the ReservedPassengers table, regardless of error or not, it will be blocked and be waiting, and can only gain access to the ReservedPassengers table and proceed with its query when A unlocks the lock on the ReservedPassengers table through a commit or rollback, to end its transaction.
This shows the isolation of transaction in the sense that these 2 actions will not interfere with each other and each transaction is performed "atomically" as a whole, with the use of locks so there there is no undefined behaviour. Transactions can only proceed when it can be performed in its entirety at once without interference from other transactions and is not blocked by other transactions using a table it requires (write access, modifications to).
*/

/* Question 10 */

/* a */
/*
The overbooking did not occur.
It probably was because the entire process executes too quickly and there was too little booking instances to cause the race condition to happen.
*/

/* b */
/*
Yes, an overbooking cna happen in theory, probably when this becomes more large scale and with more concurrent connections.
The most simple overbooking situation would be when 2 parties reserve 21 seats each and have not paid yet.
Then, both pay at roughly the same time and they pass the check for sufficient seats one after the other before the other could add their reservations into a concrete booking.
As such, since both passes the check and both end up adding into the booking, there would then be 42 booked seats which is then, an overbooking.

Eg. (My own additional script)
CALL addReservation("MIT", "HOB", 2010, 52, "Monday", "21:00:00", 21, @a);
CALL addReservation("MIT", "HOB", 2010, 52, "Monday", "21:00:00", 21, @b);
... Fill up passengers or not, regardless, and contact...
Simultaneously call the below 2
CALL addPayment(@a, "name1", 123);
CALL addPayment(@b, "name2", 456);
have them both execute this condition checking directly after each other so that no party is counted as booked yet
"IF (calculateFreeSeats(flight_number) < number_seats) THEN"
then if these all happen, the overbooking will occur as they both will have their 21 people be booked.
*/

/* c */
/*

SELECT SLEEP(5) is on line 412 and is left uncommented.

My own additional script: FULL SEQUENCE: with sleep(5) right after the overbooking condition check
CALL addReservation("MIT", "HOB", 2010, 52, "Monday", "21:00:00", 21, @a);
CALL addReservation("MIT", "HOB", 2010, 52, "Monday", "21:00:00", 21, @b);
CALL addPassenger(@a, 12345, "the_a");
CALL addPassenger(@b, 67890, "the_b");
CALL addContact(@a, 12345, "a_email", 111);
CALL addContact(@b, 67890, "b_email", 222);

then! "CALL addPayment(@b, "cn", 66666);" simultaneously on both sides

Output should be the following for both sides
+----------+
| sleep(5) |
+----------+
|        0 |
+----------+
1 row in set (5.01 sec)

Query OK, 21 rows affected (5.03 sec)

Resulting in:
SELECT * FROM BookedPassengers;
+--------------+----------------+--------------+------------------+---------------+
| FlightNumber | PassportNumber | TicketNumber | ContactPassenger | PaymentInfoID |
+--------------+----------------+--------------+------------------+---------------+
|          104 |            -20 | 106603322    |            67890 |             4 |
|          104 |            -19 | 106603323    |            67890 |             4 |
|          104 |            -18 | 106603324    |            67890 |             4 |
|          104 |            -17 | 106603325    |            67890 |             4 |
|          104 |            -16 | 106603326    |            67890 |             4 |
|          104 |            -15 | 106603327    |            67890 |             4 |
|          104 |            -14 | 106603328    |            67890 |             4 |
|          104 |            -13 | 106603329    |            67890 |             4 |
|          104 |            -12 | 106603330    |            67890 |             4 |
|          104 |            -11 | 106603331    |            67890 |             4 |
|          104 |            -10 | 106603332    |            67890 |             4 |
|          104 |             -9 | 106603333    |            67890 |             4 |
|          104 |             -8 | 106603334    |            67890 |             4 |
|          104 |             -7 | 106603335    |            67890 |             4 |
|          104 |             -6 | 106603336    |            67890 |             4 |
|          104 |             -5 | 106603337    |            67890 |             4 |
|          104 |             -4 | 106603338    |            67890 |             4 |
|          104 |             -3 | 106603339    |            67890 |             4 |
|          104 |             -2 | 106603340    |            67890 |             4 |
|          104 |             -1 | 106603341    |            67890 |             4 |
|          104 |          67890 | 106603342    |            67890 |             4 |
|          104 |            -20 | 649376201    |            12345 |             3 |
|          104 |            -19 | 649376202    |            12345 |             3 |
|          104 |            -18 | 649376203    |            12345 |             3 |
|          104 |            -17 | 649376204    |            12345 |             3 |
|          104 |            -16 | 649376205    |            12345 |             3 |
|          104 |            -15 | 649376206    |            12345 |             3 |
|          104 |            -14 | 649376207    |            12345 |             3 |
|          104 |            -13 | 649376208    |            12345 |             3 |
|          104 |            -12 | 649376209    |            12345 |             3 |
|          104 |            -11 | 649376210    |            12345 |             3 |
|          104 |            -10 | 649376211    |            12345 |             3 |
|          104 |             -9 | 649376212    |            12345 |             3 |
|          104 |             -8 | 649376213    |            12345 |             3 |
|          104 |             -7 | 649376214    |            12345 |             3 |
|          104 |             -6 | 649376215    |            12345 |             3 |
|          104 |             -5 | 649376216    |            12345 |             3 |
|          104 |             -4 | 649376217    |            12345 |             3 |
|          104 |             -3 | 649376218    |            12345 |             3 |
|          104 |             -2 | 649376219    |            12345 |             3 |
|          104 |             -1 | 649376220    |            12345 |             3 |
|          104 |          12345 | 649376221    |            12345 |             3 |
+--------------+----------------+--------------+------------------+---------------+
42 rows in set (0.00 sec)
*/

/* d */
/*
My approach is as attached and also shown below:

LOCK TABLES BookedPassengers WRITE, ReservedPassengers WRITE, PaymentInfo WRITE, Flights READ, WeeklySchedule READ, Routes READ, PriceScheme READ;
SELECT "Making payment, supposed to work for one session and be denied for the other" as "Message";
CALL addPayment (@a, "Sauron",7878787878);
UNLOCK TABLES;

This works and I believe is quite optimal as only the relevant TABLES are locked for as short a period as possible and only those that require or are possibly modified, are given a WRITE LOCK, else a normal READ LOCK is alright and still allows other parties to read and use the tables.
Since the main issue of the overbooking lies in BookedPassengers being read one after the other in addPayment without the entirety of addPayment concluding on either side, I just need to lock the BookedPassengers Table and the other tables are locked along as they are used in addPayment.
The tables are UNLOCKed right after so it is locked for just this minimal period of addPayment.
This is what I believe to be optimal if only the script is allowed to be modified.
*/


/*
Secondary Index:
With regards to my database's design, I believe a secondary index on the (DepartureAirport, DestinationAirport, RouteYear) fields would be good.
This secondary index could be based off a primary index actually as the composite of these 3 field should be unique.
The records in the file could be sorted or hashed, but preferably sorted to make it easier for further indexing, since insertion would be relatively infrequent, and probably like only once a year when the next year's routes are added at once.
Since the records are not prone to insertion or deletion, the primary focus of this index would be to speed up retrieval since this fields are commonly used for reservation booking or even looking at the flights from location to location so these are important fields for retrieval but this table will rarely experience insertion or deletion so picking data structures optimised for retrieval is ideal.
*/