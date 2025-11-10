from flask import Flask
from controller.database import db

app = Flask(__name__)
db.init_app(app)

@app.route('/')
def index():
    return "Hello World!!!"

@app.route('/about')
def about():
    return "About Page..."


if __name__ == "__main__":
    app.run()
