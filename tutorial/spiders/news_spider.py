from pathlib import Path

import scrapy


class NewsSpider(scrapy.Spider):
    name = "news"
    start_urls = [
        "https://agenciabrasil.ebc.com.br/ultimas",
    ]
    
    def parse(self, response, page = 1):
        links = response.css('a[href*="/noticia/"]::attr(href)').getall()
        for link in links:
            yield response.follow(link, callback=self.parse_noticia)
        next_page = response.css('li.pager-next a::attr(href)').get()
        if next_page is not None and page < 2:
            yield response.follow(next_page, callback=self.parse, cb_kwargs={"page": page + 1})

    def parse_noticia(self, response):
        paragrafos = []
        for p in response.css("p"):
            texto = "".join(p.css("*::text").getall()).strip()
            if texto:
                paragrafos.append(texto)
        yield {
            "url": response.url,
            "title": response.css(".titulo-materia::text").get(), # content.css(".titulo-noticia::text").get()
            "resume": response.css(".linha-fina-noticia::text").get(),
            "text": paragrafos,
            "author": response.css("div.autor-noticia::text").get(),
            "date": response.css(".data::text").get(),
            "image": response.css("div.capa-materia img::attr(src)").getall(),
            "section": response.css(".row-tags a::text").getall()
        }