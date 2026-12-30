import json
from urllib.request import Request, urlopen

from flask import Flask, Response
from functions.constants import FORECAST_DAYS  # type: ignore
from functions.log import printLog  # type: ignore
from lxml import etree


def weatherForecast_def(app: Flask) -> str | Response:
    printLog(app, "Info", "Serving weather forecasts")
    try:
        request = Request(
            "https://www.3bmeteo.com/meteo/manta", headers={"User-Agent": "Mozilla/5.0"}
        )

        page = urlopen(request)
        page = page.read().decode("utf-8")
        page = etree.HTML(page)

        forecasts: list[dict[str, str]] = []

        for i in range(2, FORECAST_DAYS + 2):

            icon: str = page.xpath(  # type: ignore
                f"//div[@id='weather-days']/a[{i}]/div/img/@src"
            )[0]

            temps = page.xpath(  # type: ignore
                f"//div[@id='weather-days']/a[{i}]/div/span[2]/span/text()"
            )
            assert isinstance(temps, list)

            if len(temps) == 0:
                minTemp: str = "n.d."
                maxTemp: str = "n.d."
            else:
                minTemp: str = str(temps[0][:-1])  # type: ignore
                maxTemp: str = str(temps[1][:-1])  # type: ignore

            try:
                day: str = page.xpath(  # type: ignore
                    f"//div[@id='weather-days']/a[{i}]/div/span[1]/{"span/" if i > 2 else ""}text()"
                )[0]
            except IndexError:
                day: str = page.xpath(  # type: ignore
                    f"//div[@id='weather-days']/a[{i}]/div/div/{"span/" if i > 2 else ""}text()"
                )[0]

            forecast: dict[str, str] = {  # type: ignore
                "day": day.strip().capitalize(),
                "icon": icon,
                "minTemp": minTemp,
                "maxTemp": maxTemp,
            }
            forecasts.append(forecast)

        return Response(json.dumps(forecasts), mimetype="application/json")

    except Exception as e:
        printLog(app, "Err", f"Error while serving weather forecasts: {e}")
        return json.dumps("Error")
