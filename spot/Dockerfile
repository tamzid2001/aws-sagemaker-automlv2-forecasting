FROM python:3.12-slim AS cpu
RUN pip install --no-cache-dir numpy==2.3.5 scikit-learn==1.8.0 Pillow==12.1.1
COPY train.py /opt/program/train.py
ENV PYTHONUNBUFFERED=1
ENTRYPOINT ["python", "/opt/program/train.py"]

FROM cpu AS llm
RUN pip install --no-cache-dir torch==2.8.0 transformers==4.57.6 peft==0.18.0
ENV HF_HUB_OFFLINE=1
