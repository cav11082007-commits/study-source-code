SELECT full_name, 
coalesce(email,'No email') as email 
-- Nếu như email khác NULL thì in ra email.value
--  còn không thì in ra No email
from employees;