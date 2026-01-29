FROM python:3.10-slim

WORKDIR /app

COPY actions/requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "-m", "rasa_sdk", "--actions", "actions"]
