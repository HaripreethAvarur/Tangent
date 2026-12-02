# The Tangent backend as a container: the same server Render runs, for local development and self-hosting.
FROM python:3.11-slim

WORKDIR /app

# Install dependencies first, so code changes do not reinstall everything.
COPY requirements.txt ./
COPY tangent_core ./tangent_core
RUN pip install --no-cache-dir -r requirements.txt

# Then the code itself.
COPY . .

# PORT and DATABASE_URL come from the environment (see docker-compose.yml and docs/SELF_HOSTING.md).
ENV PORT=8000
EXPOSE 8000
CMD ["python", "main.py"]
