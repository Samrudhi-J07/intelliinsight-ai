# IntelliInsight AI

IntelliInsight AI is a powerful, AI-driven Business Intelligence platform designed to provide actionable insights, predictive modeling, and interactive data visualizations.

## Project Structure
- `backend/`: FastAPI application for the backend APIs.
- `frontend/`: Streamlit application for the interactive UI.
- `docker/`: Dockerfiles and container configurations.
- `tests/`: Unit and integration tests.
- `docs/`: Project documentation.
- `notebooks/`: Jupyter notebooks for data exploration and experimentation.

## Features
- **AI-Powered Analytics**: Leverage LLMs for data querying and insights generation.
- **Interactive Dashboards**: Built with Streamlit and Plotly for rich data visualization.
- **Predictive Modeling**: Incorporating Prophet and Scikit-learn for forecasting.
- **Robust Backend**: Fast and scalable API powered by FastAPI and PostgreSQL.

## Setup Instructions

### Prerequisites
- Docker and Docker Compose
- Python 3.10+ (for local development without Docker)

### Running with Docker Compose
1. Clone the repository.
2. Copy the environment template:
   ```bash
   cp .env.template .env
   ```
3. Fill in your actual values in the `.env` file (e.g., `OPENAI_API_KEY`).
4. Build and start the services:
   ```bash
   docker-compose up --build
   ```
5. Access the applications:
   - Frontend: http://localhost:8501
   - Backend API Docs: http://localhost:8000/docs
