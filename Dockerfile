FROM python:3.13.5-slim

WORKDIR /app

# Menginstal dependensi sistem
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy file requirements terlebih dahulu untuk caching yang efisien
COPY requirements.txt ./

# Install library Python
RUN pip3 install -r requirements.txt

# Copy seluruh isi direktori saat ini (root) ke dalam container
COPY . .

EXPOSE 8501

HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health

# Ubah ENTRYPOINT agar menjalankan file di root, bukan di dalam src/
ENTRYPOINT ["streamlit", "run", "streamlit_app.py", "--server.port=8501", "--server.address=0.0.0.0"]