FROM python:3.11-slim

# Prevent Python from writing .pyc files to disc
# Prevent Python from buffering stdout and stderr(ensures logs appear properly)
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Set the working directory to /app
WORKDIR /app

# Install system dependencies required for building Python packages and PostgreSQL
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libpq-dev && \
    rm -rf /var/lib/apt/lists/*

# Copy the requirements file and install Python dependencies
COPY requirements/ /app/requirements/
ARG ENVIRONMENT=prod
RUN pip install --no-cache-dir -r requirements/${ENVIRONMENT}.txt

# Copy the rest of the application code into the container
COPY . /app/

# Copy and make entrypoint script executable
COPY scripts/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# Expose port 8000 for the Django application
# CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
ENTRYPOINT ["/entrypoint.sh"]
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3", "--threads", "2"]