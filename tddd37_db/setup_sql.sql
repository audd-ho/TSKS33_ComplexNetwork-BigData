/*
/home/audd/Downloads/TSKS33/TSKS33/TSKS33-sandbox/tddd37_db/setup_sql.sql
*/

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
    DepartureAirport VARCHAR(3) NOT NULL,
    DestinationAirport VARCHAR(3) NOT NULL,
    CONSTRAINT PK_Routes PRIMARY KEY (RouteID),
    CONSTRAINT FK_Routes_DepartureAirport FOREIGN KEY (DepartureAirport) REFERENCES Airports(AirportCode),
    CONSTRAINT FK_Routes_DestinationAirport FOREIGN KEY (DestinationAirport) REFERENCES Airports(AirportCode)
);

CREATE TABLE WeeklySchedule (
    ScheduleFlightID INT NOT NULL AUTO_INCREMENT,
    RouteID INT NOT NULL,
    ScheduleYear INT NOT NULL,
    /*DayOfWeek ENUM("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday") NOT NULL,*/
    DayOfWeek VARCHAR(10) NOT NULL,
    DepartureTime TIME NOT NULL,
    CONSTRAINT PK_WeeklySchedule PRIMARY KEY (ScheduleFlightID),
    CONSTRAINT FK_WeeklySchedule_RouteID FOREIGN KEY (RouteID) REFERENCES Routes(RouteID)
);

CREATE TABLE Flights (
    FlightNumber INT NOT NULL,
    ScheduleFlightID INT NOT NULL,
    Week INT NOT NULL,
    /*DayOfWeek ENUM("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday") NOT NULL,*/
    CONSTRAINT PK_Flights PRIMARY KEY (FlightNumber),
    CONSTRAINT FK_Flights_ScheduleFlightID FOREIGN KEY (ScheduleFlightID) REFERENCES WeeklySchedule(ScheduleFlightID)
);

CREATE TABLE PriceScheme (
    Year INT NOT NULL,
    DayOfWeek VARCHAR(10) NOT NULL,
    PriceFactor DOUBLE NOT NULL,
    CONSTRAINT PK_PriceScheme PRIMARY KEY (Year, DayOfWeek)
);

CREATE TABLE Passengers (
    PassportNumber INT NOT NULL,
    Name VARCHAR(30) NOT NULL,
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
    CONSTRAINT PK_ReservedPassengers PRIMARY KEY (FlightNumber, PassportNumber),
    CONSTRAINT FK_ReservedPassengers_FlightNumber FOREIGN KEY (FlightNumber) REFERENCES Flights(FlightNumber),
    CONSTRAINT FK_ReservedPassengers_PassportNumber FOREIGN KEY (PassportNumber) REFERENCES Passengers(PassportNumber)
);
