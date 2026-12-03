FROM python:3.12-slim
WORKDIR /app
COPY demo_app.py demo_server.py ./
USER 65534
EXPOSE 8080
CMD ["python","demo_server.py"]
