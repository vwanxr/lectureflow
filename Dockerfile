FROM python:3.12-slim

RUN apt-get update && \
    apt-get install -y --no-install-recommends fonts-dejavu-core && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /bot

RUN pip install --no-cache-dir gunicorn pillow reportlab pypdf python-docx matplotlib==3.10.8 pymupdf

COPY bot.py .

ENV HOME=/tmp MPLCONFIGDIR=/tmp/mpl MPLBACKEND=Agg

USER nobody

CMD ["sh","-c","exec gunicorn --no-control-socket --bind 0.0.0.0:$PORT --workers 1 --threads 4 bot:app"]
