FROM python:3.12-slim
RUN pip install --no-cache-dir flask==3.1.0
WORKDIR /app
COPY app.py seed.py ./
CMD ["sh", "-c", "python seed.py && python app.py"]
