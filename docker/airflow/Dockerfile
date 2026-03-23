FROM apache/airflow:2.7.0-python3.9

# Install project dependencies (Airflow base image already includes Airflow).
USER airflow
COPY requirements.txt /requirements.txt
RUN pip install --no-cache-dir -r /requirements.txt

# Make Airflow home group-writable so we can run with an arbitrary UID:0.
USER root
RUN chown -R root:0 /opt/airflow && chmod -R g+rwX /opt/airflow

USER airflow

