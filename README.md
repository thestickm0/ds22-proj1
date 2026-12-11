# ds22-proj1
# Data Project 1: Build Your Own Containerized ETL Pipeline
Choose a dataset and build a pipeline that extracts data, transforms it, and loads the result into a storage location. Package the pipeline with Docker so another person can run it with your sample data. 



## Run without building for extra credit +5 points
```bash
docker run --rm -v "$(pwd)/output:/app/output" ghcr.io/thestickm0/penguin-etl:v1.0.0
```


![alt text](image.png)