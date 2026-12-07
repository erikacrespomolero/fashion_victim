# Image for Hugging Face Spaces (free tier: 16 GB RAM). Also runs anywhere with Docker.
FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
        libgl1 libglib2.0-0 libxcb1 libheif1 \
    && rm -rf /var/lib/apt/lists/*

# Hugging Face runs containers as user 1000.
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH \
    FAV_BACKGROUND_MODEL=isnet-general-use \
    FAV_MATERIAL_MODEL=openai/clip-vit-base-patch32
WORKDIR /home/user/app

# CPU-only PyTorch keeps the image small.
RUN pip install --no-cache-dir torch torchvision --index-url https://download.pytorch.org/whl/cpu
COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download the models at build time so the first scan is not slow.
RUN python -c "from rembg import new_session; new_session('isnet-general-use')" \
    && python -c "from transformers import CLIPModel, CLIPProcessor; n='openai/clip-vit-base-patch32'; CLIPModel.from_pretrained(n); CLIPProcessor.from_pretrained(n)"

COPY --chown=user . .

EXPOSE 7860
CMD ["streamlit", "run", "main.py", "--server.port=7860", "--server.address=0.0.0.0", \
     "--server.headless=true", "--server.enableCORS=false", "--server.enableXsrfProtection=false"]
