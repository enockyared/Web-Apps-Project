pip install -r requirements.txt
flask --app app:create_app shell
>>> from app.db import db
>>> db.create_all()
>>> exit()




How to run it:
python -m app.main





Manual API Testing (curl):

Create User:
curl -X POST http://127.0.0.1:5000/users/ \
-H "Content-Type: application/json" \
-d '{"first_name":"Enock","last_name":"Yared","username":"eyared","password":"pass","balance":500}'

List Users:
curl http://127.0.0.1:5000/users/

Create Portfolio:
curl -X POST http://127.0.0.1:5000/portfolios/ \
-H "Content-Type: application/json" \
-d '{"name":"Main","description":"Primary","balance":1000,"user_id":1}'

Buy Security:
curl -X POST http://127.0.0.1:5000/portfolios/1/buy \
-H "Content-Type: application/json" \
-d '{"symbol":"AAPL","quantity":2}'

Harvest (Sell) Security:
curl -X POST http://127.0.0.1:5000/portfolios/1/harvest \
-H "Content-Type: application/json" \
-d '{"symbol":"AAPL","quantity":1,"price":120}'