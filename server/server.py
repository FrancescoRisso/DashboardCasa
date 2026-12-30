import json
import logging

from flask import Flask, request
from functions.consumptions import bticino_consumptions_def, fronius_consumptions_def
from functions.current_temperatures import current_temperatures
from functions.current_weather import weatherNow_def
from functions.exec_on_cmi import change_temperature, set_on_off, toggle_season_mode
from functions.heating_status import (
    get_heating_on_off,
    get_heating_winter_summer,
    heating_status_def,
)
from functions.log import printLog
from functions.schedules import cron_action_def, get_schedules, override_schedules
from functions.weather_forecast import weatherForecast_def

log = logging.getLogger("werkzeug")
log.setLevel(logging.ERROR)


app = Flask(__name__)

try:
    with open("Settings/Settings.json") as f:
        settings = json.load(f)

    for key in [
        "SQL_dialect",
        "SQL_username",
        "SQL_password",
        "SQL_host",
        "SQL_dbname",
        "CMI_username",
        "CMI_password",
    ]:
        settings[key]

except Exception as e:
    missing = e.__str__().replace("'", "")
    printLog(app, "Err", f"Settings are missing or incomplete ({missing}): aborting")
    quit(-1)


@app.route("/api/weatherNow")
def weatherNow():
    return weatherNow_def(app)


@app.route("/api/weatherForecast")
def weatherForecast():
    return weatherForecast_def(app)


@app.route("/api/tempInterna")
def tempInterna():
    return current_temperatures(app, settings, True)


@app.route("/api/tempEsterna")
def tempEsterna():
    return current_temperatures(app, settings, False)


@app.route("/api/heatingStatus")
def heating_status():
    return json.dumps(get_heating_on_off(app, settings))


@app.route("/api/heatingTemperatures")
def heating_temps():
    return heating_status_def(app, True, settings)


@app.route("/api/coolingTemperatures")
def cooling_temps():
    return heating_status_def(app, False, settings)


@app.route("/api/consumptions/bticino")
def consumptions_bticino():
    return bticino_consumptions_def(app)


@app.route("/api/consumptions/fronius")
def consumptions_fronius():
    return fronius_consumptions_def(app)


@app.route("/api/schedules", methods=["GET", "POST"])
def schedules():
    if request.method == "GET":
        return get_schedules(app)

    return override_schedules(app, request.data)


@app.route("/api/cronAction", methods=["GET"])
def cron_action():
    return cron_action_def(app, settings)


@app.route("/api/toggleHeating", methods=["GET"])
def toggle_heating():
    set_on_off(app, settings, not get_heating_on_off(None, settings))
    return "{}"


@app.route("/api/changeHeatingTemp/<room_id>/<temp>", methods=["GET"])
def change_heating_temp(room_id: str, temp: str):
    change_temperature(app, settings, int(room_id), float(temp), True)
    return "{}"


@app.route("/api/changeCoolingTemp/<room_id>/<temp>", methods=["GET"])
def change_cooling_temp(room_id: str, temp: str):
    change_temperature(app, settings, int(room_id), float(temp), False)
    return "{}"


@app.route("/api/summerWinterMode", methods=["GET"])
def summer_winter_mode():
    return json.dumps(get_heating_winter_summer(app, settings))


@app.route("/api/toggleSummerWinterMode", methods=["GET"])
def toggle_summer_winter_mode():
    toggle_season_mode(
        app, settings, get_heating_winter_summer(None, settings) == "winter"
    )
    return "{}"


if __name__ == "__main__":
    app.run(port=3001)
else:
    gunicorn_logger = logging.getLogger("gunicorn.error")
    app.logger.handlers = gunicorn_logger.handlers
    app.logger.setLevel(gunicorn_logger.level)
