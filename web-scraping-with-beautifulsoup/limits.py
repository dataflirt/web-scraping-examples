"""7. What BeautifulSoup cannot do: it parses the HTML it is given and runs no JavaScript."""
from bs4 import BeautifulSoup

from common import fetch

server = BeautifulSoup(fetch("/catalog/"), "lxml")
script_drawn = BeautifulSoup(fetch("/app/"), "lxml")

print("/catalog/ product cards:", len(server.select("article.product-card")))
print("/app/     product cards:", len(script_drawn.select("article.product-card")))
print("/app/     container:", script_drawn.select_one("#app"))
