from flask import Flask
from controller.database import db
from controller.config import Config

app = Flask(__name__)
app.config.from_object(Config)
# app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.sqlite3'
db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    return "Hello World!!!"

@app.route('/about')
def about():
    return "About Page..."


if __name__ == "__main__":
    app.run()
