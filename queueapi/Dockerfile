FROM python:3.12-slim AS build
WORKDIR /app
COPY queueapi/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY common.py queueapi/app.py ./
RUN python -m compileall -q .
FROM build AS test
RUN pip install --no-cache-dir pytest==8.4.2
COPY queueapi/test_app.py .
CMD ["python","-m","unittest","-v"]
FROM build AS runtime
USER 10001
EXPOSE 8000
CMD ["python","app.py"]
