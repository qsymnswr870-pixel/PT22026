FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir Flask==3.1.2 mysql-connector-python==9.4.0
COPY app.py .
CMD ["python", "app.py"]
