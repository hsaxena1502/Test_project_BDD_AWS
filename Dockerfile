# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl unzip nodejs firefox-esr \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy project files into container
COPY . .

# Run Behave and generate HTML report
CMD ["behave", "-f", "pretty", "-f", "html", "-o", "Reports/report.html", "features"]
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl unzip nodejs firefox-esr \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy project files into container
COPY . .

# Run Behave and generate HTML report
CMD ["behave", "-f", "pretty", "-f", "html", "-o", "Reports/report.html", "features"]

