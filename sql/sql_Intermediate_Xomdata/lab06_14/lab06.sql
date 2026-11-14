--14. Thực hành nhân viên trên lương trung bình 
select full_name, department, salary 
from employees
where salary > (select avg(salary) from employees) -- Vì where làm việc theo cơ chế chảy dòng nên , trong khi avg là thao tác gom tụ 
order by salary desc
--Second method
WITH AvgSalaryCTE AS (
    SELECT AVG(salary) AS avg_sal 
    FROM employees
) -- Tạo một table mới với with 
SELECT e.full_name, e.department, e.salary
FROM employees e, AvgSalaryCTE a
WHERE e.salary > a.avg_sal
ORDER BY e.salary DESC;
