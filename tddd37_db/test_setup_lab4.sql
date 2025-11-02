INSERT INTO PriceScheme VALUES (2017, "Monday", 2);
INSERT INTO PriceScheme VALUES (2017, "Tuesday", 3);
INSERT INTO PriceScheme VALUES (2017, "Wednesday", 4);
INSERT INTO PriceScheme VALUES (2017, "Thursday", 5);
INSERT INTO PriceScheme VALUES (2017, "Friday", 6);
INSERT INTO PriceScheme VALUES (2017, "Saturday", 7);
INSERT INTO PriceScheme VALUES (2017, "Sunday", 8);
INSERT INTO PriceScheme VALUES (2017, "YEAR", 17);


INSERT INTO PriceScheme VALUES (2018, "Monday", 20);
INSERT INTO PriceScheme VALUES (2018, "Tuesday", 30);
INSERT INTO PriceScheme VALUES (2018, "Wednesday", 40);
INSERT INTO PriceScheme VALUES (2018, "Thursday", 50);
INSERT INTO PriceScheme VALUES (2018, "Friday", 60);
INSERT INTO PriceScheme VALUES (2018, "Saturday", 70);
INSERT INTO PriceScheme VALUES (2018, "Sunday", 80);
INSERT INTO PriceScheme VALUES (2018, "YEAR", 18);


CALL addDestination("ABC", "ABCname", "country1");
CALL addDestination("XYZ", "XYZname", "country2");
CALL addDestination("DEF", "DEFname", "country3");
CALL addRoute("ABC", "XYZ", 2017, 1000);
CALL addRoute("XYZ", "DEF", 2018, 1000);
CALL addFlight("ABC", "XYZ", 2017, "Thursday", "15:40:55");
CALL addFlight("XYZ", "DEF", 2018, "Tuesday", "11:20:15");
SELECT calculatePrice(50);
SELECT calculatePrice(100);




/*

SELECT RouteID, DayOfWeek FROM WeeklySchedule WHERE ScheduleFlightID = (SELECT ScheduleFlightID FROM Flights WHERE FlightNumber = 50);
SELECT ScheduleFlightID FROM Flights WHERE FlightNumber = 50;

SELECT RouteID, DayOfWeek 
FROM WeeklySchedule 
WHERE ScheduleFlightID = (
    SELECT ScheduleFlightID
    FROM Flights
    WHERE FlightNumber = 10
);

SELECT RouteYear
FROM Routes
WHERE RouteID = 1;

SELECT PriceFactor
FROM PriceScheme
WHERE Year = 2017
AND DayOfWeek = "Thursday";

SELECT PriceFactor
FROM PriceScheme
WHERE Year = 2017
AND DayOfWeek = "YEAR";

*/