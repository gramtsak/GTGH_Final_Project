FROM python:3.11.14-slim
 
WORKDIR /app
 
# Install uv
RUN python -m pip install --no-cache-dir -U pip uv
 
# Copy everything (so uv can see src/ during sync)
COPY . .
 
# Install deps from lockfile
RUN uv sync --frozen --no-dev
 
# Streamlit default port
EXPOSE 8501

WORKDIR src/final_genai_project
 
# Run Streamlit (point it at your module entry file)
CMD ["uv", "run", "streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501"]