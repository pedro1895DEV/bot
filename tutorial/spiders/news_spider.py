from pathlib import Path

import scrapy


class NewsSpider(scrapy.Spider):
    name = "news"
    start_urls = [
        "https://agenciabrasil.ebc.com.br/ultimas",
    ]
    
    def parse(self, response, page = 1):
        links = set(
            response.css('.links-editorias')[0].css('a[href*="/"]::attr(href)').getall()[1:]
            #response.css('a[href*="/noticia/"]::attr(href)').getall()
        )
        for link in links:
            if "/noticia/" in link:
                yield response.follow(link, callback=self.parse_noticia)
            else:
                yield response.follow(link, callback=self.parse_editoria)
        next_page = response.css('li.pager-next a::attr(href)').get()
        if next_page is not None and page < 2:
            yield response.follow(next_page, callback=self.parse, cb_kwargs={"page": page + 1})

    def parse_editoria(self, response, page = 1):
        links = response.css('a[href*="/noticia/"]::attr(href)').getall()
        for link in links:
            yield response.follow(link, self.parse_noticia)
        next_page = response.css('li.pager-next a::attr(href)').get()
        if next_page is not None and page < 2:
            yield response.follow(next_page, callback=self.parse_editoria, cb_kwargs={"page": page + 1})

    def parse_noticia(self, response):
        paragrafos = []
        for p in response.css(".conteudo-noticia > p"):
            if p.css('a[href*="whatsapp.com"]'):
                continue
            texto = "".join(p.css("*::text").getall())
            texto = " ".join(texto.split())
            if texto:
                paragrafos.append(texto)
        yield {
            "url": response.url,
            "title": response.css(".titulo-materia::text").get().strip(),
            "resume": response.css(".linha-fina-noticia::text").get().strip(),
            "text": " ".join(paragrafos),
            "author": response.css("div.autor-noticia::text").get().strip(),
            "date": response.css(".data::text").get().strip(),
            "image": response.css("div.capa-materia img::attr(src)").getall(),
            "section": response.css(".editoria::text").get()
        }