FROM python:3.12-slim AS build
WORKDIR /app
COPY store/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY common.py store/app.py ./
RUN python -m compileall -q .
FROM build AS test
RUN pip install --no-cache-dir pytest==8.4.2
COPY store/test_app.py .
CMD ["python","-m","unittest","-v"]
FROM build AS runtime
USER 10001
EXPOSE 8000
CMD ["python","app.py"]
