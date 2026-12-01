# One container for the surviving tool (SCRUM-466): the pinned install, a non-root user,
# and an entry point that runs a sample log pair end to end.
FROM python:3.11-slim

# The tool only reads logs and writes its CSV and PNG, so it runs unprivileged.
RUN useradd -m -s /bin/bash cfa

WORKDIR /app

# The pins are copied first, so the dependency layer is reused until they change.
COPY requirements.txt .
RUN pip install --upgrade pip && pip install --no-cache-dir -r requirements.txt

COPY --chown=cfa:cfa . .

USER cfa

# Override the arguments to validate another pair; --dir reads a directory of pairs.
ENTRYPOINT ["python", "rt_data_validation.py"]
CMD ["--sut", "tests/data/sut_sample.log", "--test", "tests/data/test_driver_sample.log"]
