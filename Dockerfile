FROM python:3.11-slim

WORKDIR /app

COPY . .

RUN pip install uv
RUN uv sync

EXPOSE 8000
EXPOSE 3000

CMD ["uv", "run", "reflex", "run", "--env", "prod", "--backend-port", "8000"]