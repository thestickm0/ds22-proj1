FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt . 
# ^ Installs dependencies for reproducibility
RUN pip install --no-cache-dir -r requirements.txt


# Copies the pipeline, sample data, and tests into the Docker image
COPY src/ src/
COPY data/ data/
COPY tests/ tests/

# runs the full pipeline
CMD ["python", "-m", "src.pipeline"]