import json
from urllib.request import Request, urlopen

from flask import Flask
from functions.log import printLog  # type: ignore
from lxml import etree


def weatherNow_def(app: Flask) -> str:
    printLog(app, "Info", "Serving current weather")

    try:
        request = Request(
            "https://www.3bmeteo.com/meteo/manta", headers={"User-Agent": "Mozilla/5.0"}
        )

        page = urlopen(request)
        page = page.read().decode("utf-8")
        page = etree.HTML(page)

        svg: str = page.xpath("//div[@class='body']/div[@class='flex-center space-between']/div[1]/div[1]/div/img/@src")[0]  # type: ignore

        temp = page.xpath(  # type: ignore
            "//div[@class='body']/div[@class='flex-center space-between']/div[1]/div[1]/div/text()"
        )[0][:-1]

        return json.dumps({"icon": svg, "temperature": temp})

    except Exception as e:
        printLog(app, "Err", f"Error while serving current weather: {e}")
        return json.dumps("Error")
