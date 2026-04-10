FROM python:3.11-slim

WORKDIR /app

COPY . .

RUN pip install --no-cache-dir\
    requests \
    pymongo

RUN pip install --no-cache-dir\
    pillow \
    mysql-connector-python

RUN pip install --no-cache-dir\
    python-dotenv
    
RUN chmod -R 755 /app

CMD ["python3", "scraper.py"]


