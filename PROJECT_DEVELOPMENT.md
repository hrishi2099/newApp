# Project Development Overview

This document provides an overview of the project's development based on the current file structure.

## File Structure and Inferred Purpose

*   **`data/`**: This directory likely stores data used by the application.

*   **`db/docker-compose.yml`**: This file suggests that the project uses Docker to manage its database environment. It probably defines the database service, its configuration, and how it connects to the rest of the application.

*   **`frontend/index.html`**: This is the main entry point for the project's web-based frontend. It defines the basic structure of the user interface.

*   **`src/`**: This directory contains the core application logic, written in Python.
    *   **`api.py`**: This file likely implements the backend API that the frontend communicates with. It would handle incoming requests and send back responses.
    *   **`db_utils.py`**: This file probably contains utility functions for database operations, such as connecting to the database, and executing queries.
    *   **`detect_changes.py`**: This script's purpose is likely to detect changes in data or files, which could be part of a data processing pipeline.
    -   **`detect_holes.py`**: This script likely identifies missing data or "holes" in datasets.
    *   **`download_images.py`**: This script is probably used for downloading images from an external source.
    *   **`update_weekly.py`**: This script likely contains a scheduled task that runs weekly to perform updates, such as refreshing data or performing maintenance.
