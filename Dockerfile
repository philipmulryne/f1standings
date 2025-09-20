FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1     PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501
# Set baseUrlPath via env if you will serve under a subpath
# ENV STREAMLIT_SERVER_BASEURLPATH=/baku-clinch
CMD ["streamlit", "run", "baku_clinch_app_v2.py", "--server.address=0.0.0.0", "--server.port=8501"]
