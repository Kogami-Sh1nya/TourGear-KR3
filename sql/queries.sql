-- Q1 WHERE исправные экземпляры
SELECT id, name FROM equipment WHERE is_usable=1 ORDER BY name;

-- Q2 WHERE легкое снаряжение
SELECT name, weight_grams FROM equipment WHERE weight_grams<=1500 ORDER BY weight_grams;

-- Q3 WHERE активные выдачи
SELECT id, loan_date FROM loans WHERE status='active' ORDER BY loan_date LIMIT 5 OFFSET 0;

-- Q4 JOIN журнал выдач
SELECT l.id, e.name AS equipment, t.name AS tourist, l.loan_date, l.status FROM loans l JOIN equipment e ON e.id=l.equipment_id JOIN tourists t ON t.id=l.tourist_id ORDER BY l.id;

-- Q5 JOIN отмененные выдачи
SELECT t.name, e.inventory_code, l.loan_date FROM loans l JOIN tourists t ON t.id=l.tourist_id JOIN equipment e ON e.id=l.equipment_id WHERE l.status='cancelled';

-- Q6 Агрегаты масса и средняя цена
SELECT SUM(weight_grams) AS total_grams, AVG(daily_price) AS avg_price FROM equipment;

-- Q7 Агрегаты минимальная и максимальная цена
SELECT MIN(daily_price) AS min_price, MAX(daily_price) AS max_price, COUNT(*) AS total FROM equipment;

-- Q8 GROUP BY выдачи по статусу
SELECT status, COUNT(*) AS total FROM loans GROUP BY status ORDER BY status;

-- Q9 GROUP BY выдачи по туристам
SELECT t.name, COUNT(l.id) AS total FROM tourists t LEFT JOIN loans l ON l.tourist_id=t.id GROUP BY t.id,t.name ORDER BY total DESC;

-- Q10 GROUP BY активные по экземплярам
SELECT e.name, COUNT(l.id) AS total FROM equipment e LEFT JOIN loans l ON l.equipment_id=e.id AND l.status='active' GROUP BY e.id,e.name ORDER BY total DESC;

-- Q11 HAVING туристы с двумя выдачами
SELECT t.name,COUNT(l.id) AS total FROM tourists t JOIN loans l ON l.tourist_id=t.id GROUP BY t.id,t.name HAVING COUNT(l.id)>=2;

-- Q12 Подзапрос доступные 2030-06-15
SELECT e.id,e.name FROM equipment e WHERE e.is_usable=1 AND e.id NOT IN (SELECT equipment_id FROM loans WHERE loan_date='2030-06-15' AND status='active') ORDER BY e.name;
