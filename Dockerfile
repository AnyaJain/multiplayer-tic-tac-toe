FROM python:3.11-slim

WORKDIR /app

COPY . .

RUN pip install --no-cache-dir\
    requests \
    pymongo \
    pillow \
    mysql-connector-python \
    python-dotenv
    
RUN chmod -R 755 /app

CMD ["python", "scraper.py"]


