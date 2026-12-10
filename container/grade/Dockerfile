# Image for grading stored programs in a container (scripts/ext/hp_container_grade.py).
# Python and pytest are the versions of the primary runs (requirements-r3.txt).
FROM python:3.12.7-slim
RUN pip install --no-cache-dir --disable-pip-version-check \
    pytest==8.4.2 iniconfig==2.1.0 packaging==25.0 pluggy==1.6.0 Pygments==2.19.2
# Packages of the environment of the primary runs that a test file or a stored program imports
# (found by a scan of the imports of all task files and of all distinct final programs).
RUN pip install --no-cache-dir --disable-pip-version-check \
    PyYAML==6.0.2 toml==0.10.2 numpy==2.3.3 requests==2.32.5 \
    certifi==2025.8.3 charset-normalizer==3.4.3 idna==3.10 urllib3==2.5.0
COPY worker.py /grader/worker.py
ENV PYTHONDONTWRITEBYTECODE=1
ENTRYPOINT ["python", "-u", "/grader/worker.py"]
