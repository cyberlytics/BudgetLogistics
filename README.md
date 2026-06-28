die Test Coverage des Projektes kann gemessen werden, indem coverage im sys-src Ordner folgende Bash Befehle ausgeführt werden:
im Backend:
$env:PYTHONPATH = "BudgetLogistics-Backend"
coverage run -m unittest discover -s BudgetLogistics-Backend-Test
coverage report

im Frontend:
$env:PYTHONPATH = "BudgetLogistics-Frontend"
coverage run -m unittest discover -s BudgetLogistics-Frontend-Test
coverage report
