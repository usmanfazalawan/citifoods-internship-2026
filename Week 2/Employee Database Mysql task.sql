CREATE DATABASE EmployeeDB;
USE EmployeeDB;

CREATE TABLE Departments (
    dept_id INT PRIMARY KEY AUTO_INCREMENT,
    dept_name VARCHAR(50) NOT NULL
);

CREATE TABLE Employees (
    emp_id INT PRIMARY KEY AUTO_INCREMENT,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE,
    salary DECIMAL(10,2),
    dept_id INT,
    hire_date DATE,
    FOREIGN KEY (dept_id) REFERENCES Departments(dept_id)
);

INSERT INTO Departments (dept_name) VALUES
('IT'), ('HR'), ('Finance'), ('Marketing');

INSERT INTO Employees (first_name, last_name, email, salary, dept_id, hire_date) VALUES
('Ali', 'Khan', 'ali.khan@company.com', 75000, 1, '2023-01-15'),
('Sara', 'Ahmed', 'sara.ahmed@company.com', 65000, 2, '2022-06-01'),
('Usman', 'Tariq', 'usman.tariq@company.com', 80000, 1, '2023-03-10'),
('Hina', 'Malik', 'hina.malik@company.com', 70000, 3, '2021-11-20'),
('Bilal', 'Raza', 'bilal.raza@company.com', 60000, 4, '2024-02-05');

INSERT INTO Employees (first_name, last_name, email, salary, dept_id, hire_date)
VALUES ('Ayesha', 'Noor', 'ayesha.noor@company.com', 72000, 2, '2024-05-01');

SELECT * FROM Employees;
SELECT first_name, last_name, salary FROM Employees;
SELECT * FROM Employees WHERE salary > 70000;
SELECT * FROM Employees ORDER BY salary DESC;
SELECT COUNT(*) AS total_employees FROM Employees;
SELECT AVG(salary) AS avg_salary FROM Employees;
SELECT dept_id, COUNT(*) AS emp_count FROM Employees GROUP BY dept_id;

UPDATE Employees
SET salary = 85000
WHERE first_name = 'Usman' AND last_name = 'Tariq';

SELECT emp_id FROM Employees WHERE first_name = 'Usman' AND last_name = 'Tariq';
UPDATE Employees SET salary = 85000 WHERE emp_id = 3;
SELECT * FROM Employees WHERE salary > 70000;

SELECT emp_id FROM Employees WHERE first_name = 'Bilal';
Delete FROM Employees WHERE emp_id = 5;

-- INNER JOIN: employees with their department name
SELECT e.first_name, e.last_name, d.dept_name, e.salary
FROM Employees e
INNER JOIN Departments d ON e.dept_id = d.dept_id;

-- LEFT JOIN: all departments, even ones with no employees
SELECT d.dept_name, e.first_name, e.last_name
FROM Departments d
LEFT JOIN Employees e ON d.dept_id = e.dept_id;

-- Aggregate + Join: total salary cost per department
SELECT d.dept_name, SUM(e.salary) AS total_salary
FROM Departments d
JOIN Employees e ON d.dept_id = e.dept_id
GROUP BY d.dept_name;