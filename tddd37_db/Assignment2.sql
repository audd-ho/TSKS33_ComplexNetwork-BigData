/*Assignment 2, Audric Ho (audho681)*/
SOURCE company_schema.sql;
SOURCE company_data.sql;

/*Question 1: */

/*Question 1. List all employees, i.e., all tuples in the jbemployee relation.*/
SELECT name FROM jbemployee;
/*
+--------------------+
| name               |
+--------------------+
| Ross, Stanley      |
| Ross, Stuart       |
| Edwards, Peter     |
| Thompson, Bob      |
| Smythe, Carol      |
| Hayes, Evelyn      |
| Evans, Michael     |
| Raveen, Lemont     |
| James, Mary        |
| Williams, Judy     |
| Thomas, Tom        |
| Jones, Tim         |
| Bullock, J.D.      |
| Collins, Joanne    |
| Brunet, Paul C.    |
| Schmidt, Herman    |
| Iwano, Masahiro    |
| Smith, Paul        |
| Onstad, Richard    |
| Zugnoni, Arthur A. |
| Choy, Wanda        |
| Wallace, Maggie J. |
| Bailey, Chas M.    |
| Bono, Sonny        |
| Schwarz, Jason B.  |
+--------------------+
25 rows in set (0.00 sec)
*/

/*Question 2. List the name of all departments in alphabetical order. Note: by “name”*/
SELECT DISTINCT name FROM jbdept ORDER BY name ASC;
/*
+------------------+
| name             |
+------------------+
| Bargain          |
| Book             |
| Candy            |
| Children's       |
| Furniture        |
| Giftwrap         |
| Jewelry          |
| Junior Miss      |
| Junior's         |
| Linens           |
| Major Appliances |
| Men's            |
| Sportswear       |
| Stationary       |
| Toys             |
| Women's          |
+------------------+
16 rows in set (0.00 sec)
*/

/* Question 3. What parts are not in store? Note that such parts have the value 0 (zero)
for the qoh attribute (qoh = quantity on hand). */
SELECT name FROM jbparts WHERE qoh = 0;
/*
+-------------------+
| name              |
+-------------------+
| card reader       |
| card punch        |
| paper tape reader |
| paper tape punch  |
+-------------------+
4 rows in set (0.00 sec)
*/

/*Question 4.*/
SELECT name FROM jbemployee WHERE (salary >= 9000 AND salary <= 10000);
/*
+----------------+
| name           |
+----------------+
| Edwards, Peter |
| Smythe, Carol  |
| Williams, Judy |
| Thomas, Tom    |
+----------------+
4 rows in set (0.00 sec)
*/

/*Question 5.*/
SELECT name, (startyear-birthyear) AS started_age FROM jbemployee;
/*
+--------------------+-------------+
| name               | started_age |
+--------------------+-------------+
| Ross, Stanley      |          18 |
| Ross, Stuart       |           1 |
| Edwards, Peter     |          30 |
| Thompson, Bob      |          40 |
| Smythe, Carol      |          38 |
| Hayes, Evelyn      |          32 |
| Evans, Michael     |          22 |
| Raveen, Lemont     |          24 |
| James, Mary        |          49 |
| Williams, Judy     |          34 |
| Thomas, Tom        |          21 |
| Jones, Tim         |          20 |
| Bullock, J.D.      |           0 |
| Collins, Joanne    |          21 |
| Brunet, Paul C.    |          21 |
| Schmidt, Herman    |          20 |
| Iwano, Masahiro    |          26 |
| Smith, Paul        |          21 |
| Onstad, Richard    |          19 |
| Zugnoni, Arthur A. |          21 |
| Choy, Wanda        |          23 |
| Wallace, Maggie J. |          19 |
| Bailey, Chas M.    |          19 |
| Bono, Sonny        |          24 |
| Schwarz, Jason B.  |          15 |
+--------------------+-------------+
25 rows in set (0.00 sec)
*/

/*Question 6.*/
SELECT name FROM jbemployee WHERE name LIKE "%son,%";
/*
+---------------+
| name          |
+---------------+
| Thompson, Bob |
+---------------+
1 row in set (0.00 sec)
*/

/*Question 7.*/
SELECT name FROM jbitem WHERE supplier = (SELECT id FROM jbsupplier WHERE name = "Fisher-Price");
/*
+-----------------+
| name            |
+-----------------+
| Maze            |
| The 'Feel' Book |
| Squeeze Ball    |
+-----------------+
3 rows in set (0.00 sec)
*/

/*Question 8.*/
SELECT jbitem.name FROM jbitem, jbsupplier WHERE jbitem.supplier = jbsupplier.id AND jbsupplier.name = "Fisher-Price";
/*
+-----------------+
| name            |
+-----------------+
| Maze            |
| The 'Feel' Book |
| Squeeze Ball    |
+-----------------+
3 rows in set (0.00 sec)
*/

/*Question 9.*/
SELECT name FROM jbcity WHERE id IN (SELECT city FROM jbsupplier);
/*
+----------------+
| name           |
+----------------+
| Amherst        |
| Boston         |
| New York       |
| White Plains   |
| Hickville      |
| Atlanta        |
| Madison        |
| Paxton         |
| Dallas         |
| Denver         |
| Salt Lake City |
| Los Angeles    |
| San Diego      |
| San Francisco  |
| Seattle        |
+----------------+
15 rows in set (0.00 sec)
*/

/*Question 10.*/
SELECT name, color FROM jbparts WHERE weight > (SELECT weight FROM jbparts WHERE name = "card reader");
/*
+--------------+--------+
| name         | color  |
+--------------+--------+
| disk drive   | black  |
| tape drive   | black  |
| line printer | yellow |
| card punch   | gray   |
+--------------+--------+
4 rows in set (0.00 sec)
*/

/*Question 11. IMPT*/ 
SELECT jbp1.name, jbp1.color FROM jbparts jbp1 JOIN jbparts jbp2 ON jbp1.weight > jbp2.weight WHERE jbp2.name = "card reader";
/*
+--------------+--------+
| name         | color  |
+--------------+--------+
| disk drive   | black  |
| tape drive   | black  |
| line printer | yellow |
| card punch   | gray   |
+--------------+--------+
4 rows in set (0.01 sec)
*/

/*Question 12.*/
SELECT AVG(weight) AS black_avg FROM jbparts WHERE color = "black";
/*
+-----------+
| black_avg |
+-----------+
|  347.2500 |
+-----------+
1 row in set (0.00 sec)
*/

/*Question 13. interesting */ 
SELECT jbsupplier.name, SUM(jbparts.weight*jbsupply.quan) AS parts_total_weight FROM ((jbsupplier JOIN jbsupply ON jbsupply.supplier = jbsupplier.id) JOIN jbparts ON jbparts.id = jbsupply.part) WHERE jbsupplier.city IN (SELECT id FROM jbcity WHERE state = "mass") GROUP BY jbsupplier.name;
/*
----------+--------------------+
| name         | parts_total_weight |
+--------------+--------------------+
| DEC          |               3120 |
| Fisher-Price |            1135000 |
+--------------+--------------------+
2 rows in set (0.01 sec)
*/

/*Question 14.*/
CREATE TABLE `jbitem_new` (
  `id` int(11) NOT NULL,
  `name` varchar(20) DEFAULT NULL,
  `dept` int(11) NOT NULL,
  `price` int(11) DEFAULT NULL,
  `qoh` int(10) unsigned DEFAULT NULL,
  `supplier` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `fk_item_new_dept` (`dept`),
  KEY `fk_item_new_supplier` (`supplier`),
  CONSTRAINT `fk_item_new_dept` FOREIGN KEY (`dept`) REFERENCES `jbdept` (`id`),
  CONSTRAINT `fk_item_new_supplier` FOREIGN KEY (`supplier`) REFERENCES `jbsupplier` (`id`)
)
/*
Query OK, 0 rows affected (0.02 sec)
*/
INSERT INTO jbitem_new (SELECT * FROM jbitem WHERE price > (SELECT AVG(price) FROM jbitem));
/*
Query OK, 6 rows affected (0.01 sec)
Records: 6  Duplicates: 0  Warnings: 0
*/

/*Question 15.*/
CREATE VIEW jbitem_above_avg_view AS (SELECT * FROM jbitem WHERE price > (SELECT AVG(price) FROM jbitem));
/*
Query OK, 0 rows affected (0.00 sec)
*/

/*Question 16.*/
/*
A table is static and has to be manually updated with new information and status for both insertion, updating and deletion.
A view is dynamic and is derived from other views or tables and so any changes to the actual table will have its effect propagate to the view automatically and not require further manual update to the view unless the view's definition requires changing.
*/

/*Question 17.*/
CREATE VIEW debit_total_cost_view AS (SELECT jbsale.debit AS debit, SUM(jbsale.quantity*jbitem.price) AS total_cost FROM jbsale, jbitem WHERE jbsale.item = jbitem.id GROUP BY jbsale.debit);
/*
Query OK, 0 rows affected (0.00 sec)
*/

/*Question 18. IMPT*/
CREATE VIEW debit_total_cost_JOIN_view AS (SELECT jbsale.debit AS debit, SUM(jbsale.quantity*jbitem.price) AS total_cost FROM jbsale INNER JOIN jbitem ON jbsale.item = jbitem.id GROUP BY jbsale.debit);
/*
Query OK, 0 rows affected (0.01 sec)
*/
/*
RIGHT join is definitely the worse since we only care about transactions in the jbsales, so its either LEFT or INNER join but INNER JOIN should be faster, thus I chose and used inner join.
*/

/*Question 19.*/
/*a*/
DELETE FROM jbsale WHERE item in (SELECT id FROM jbitem WHERE supplier IN (SELECT id FROM jbsupplier WHERE city = (SELECT id FROM jbcity WHERE name = "Los Angeles")));
/*
Query OK, 1 row affected (0.00 sec)
*/
DELETE FROM jbitem WHERE supplier IN (SELECT id FROM jbsupplier WHERE city = (SELECT id FROM jbcity WHERE name = "Los Angeles"));
/*
Query OK, 2 rows affected (0.01 sec)
*/
DELETE FROM jbsupply WHERE supplier IN (SELECT id FROM jbsupplier WHERE city = (SELECT id FROM jbcity WHERE name = "Los Angeles"));
/*
Query OK, 0 rows affected (0.00 sec)
*/
/*Extra due to the new table made earlier in Question 14*/
DELETE FROM jbitem_new WHERE supplier IN (SELECT id FROM jbsupplier WHERE city = (SELECT id FROM jbcity WHERE name = "Los Angeles"));
/*
Query OK, 1 row affected (0.00 sec)
*/
DELETE FROM jbsupplier WHERE city = (SELECT id FROM jbcity WHERE name = "Los Angeles");
/*
Query OK, 1 row affected (0.00 sec)
*/
/*b*/
/*
Other tables had values that required to be deleted as they were foreign keys of the "id" primary key of jbsupplier and this propagates on from the tables and other table that has foreign keys based on those tables and so on so the effect of deleting has to cascade on to ensure the foreign key contraint is met and upheld. Preventing violations of the contraint.
*/

/*Question 20.*/
DROP VIEW IF EXISTS jbsale_supply;
/*
Query OK, 0 rows affected, 1 warning (0.00 sec)
*/
CREATE VIEW jbsale_supply(supplier, item, quantity_sold, quantity_delivered) AS (
    SELECT jbsupplier.name, jbitem.name, IFNULL(jbsale.quantity, 0), IFNULL(jbitem.qoh+jbsale.quantity, jbitem.qoh)
    FROM (jbsupplier JOIN jbitem ON jbsupplier.id = jbitem.supplier) LEFT JOIN jbsale ON jbitem.id = jbsale.item
);
/*
Query OK, 0 rows affected (0.01 sec)
*/
SELECT supplier, sum(quantity_sold) AS supplier_sold_items, sum(quantity_delivered) AS supplier_delivered_items FROM jbsale_supply GROUP BY supplier;