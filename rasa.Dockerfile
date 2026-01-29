FROM python:3.11-slim

WORKDIR /app

# Install OS dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install Rasa Pro
# Using the extra-index-url for Rasa Pro releases
RUN pip install --no-cache-dir \
    rasa-pro==3.15.7 \
    rasa-sdk==3.15.0 \
    qdrant-client \
    openai \
    --extra-index-url https://europe-west3-python.pkg.dev/rasa-releases/rasa-pro/simple

COPY . .

EXPOSE 5005

CMD ["rasa", "run", "--enable-api", "--debug", "--cors", "*"]
