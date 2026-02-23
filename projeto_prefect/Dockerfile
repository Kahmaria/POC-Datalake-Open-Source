FROM python:3.10-slim

WORKDIR /app
COPY projeto_prefect/requirements.txt .
COPY ../docker/wait-for-postgres.sh /wait-for-postgres.sh
RUN chmod +x /wait-for-postgres.sh
RUN pip install -r requirements.txt

COPY projeto_prefect/flows/ flows/

CMD ["prefect", "server", "start"]