from flask import Flask
from app.routes.forecast import bp as forecast_bp


def create_app():
    app = Flask(__name__)
    app.register_blueprint(forecast_bp)
    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True)
