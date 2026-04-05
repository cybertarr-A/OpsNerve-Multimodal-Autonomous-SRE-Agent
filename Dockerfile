# Use the official, modern Python 3.12 slim image for a tiny footprint
FROM python:3.12-slim

# Set the working directory inside the container
WORKDIR /app

# Install system dependencies required for image processing (Pillow/Matplotlib)
# NOTE: Using 'libgl1' instead of the deprecated 'libgl1-mesa-glx'
RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copy the requirements file and install dependencies safely
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Expose the port FastAPI runs on
EXPOSE 8000

# Command to run the production server
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]