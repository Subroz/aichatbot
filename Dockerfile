FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY telegram_bot.py .

# Create directory for data persistence
RUN mkdir -p /app/data

# Set environment variable for data file location
ENV USER_DATA_FILE=/app/data/user_data.json

# Run the bot
CMD ["python", "-u", "telegram_bot.py"]
