# 🐳 Docker & DockerHub — Complete Guide

> A full reference for building, running, managing containers, and working with DockerHub.  
> Based on a real-world Flask app workflow using `tweakster24/table`.

---

## Table of Contents

1. [What is Docker?](#1-what-is-docker)
2. [Installing Docker](#2-installing-docker)
3. [Core Concepts](#3-core-concepts)
4. [Dockerfile](#4-dockerfile)
5. [Building Images](#5-building-images)
6. [Running Containers](#6-running-containers)
7. [Managing Containers](#7-managing-containers)
8. [Managing Images](#8-managing-images)
9. [Volumes & Persistent Data](#9-volumes--persistent-data)
10. [Environment Variables](#10-environment-variables)
11. [DockerHub — Push & Pull](#11-dockerhub--push--pull)
12. [Docker Networking](#12-docker-networking)
13. [Docker System Cleanup](#13-docker-system-cleanup)
14. [Real-World Workflow — Flask App](#14-real-world-workflow--flask-app)
15. [Quick Reference Cheat Sheet](#15-quick-reference-cheat-sheet)

---

## 1. What is Docker?

Docker is a platform that lets you **package an application and all its dependencies** into a portable unit called a **container**. Containers run the same way on any machine — your laptop, a server, or the cloud.

| Concept | Meaning |
|--------|---------|
| **Image** | A blueprint/snapshot of your app (read-only) |
| **Container** | A running instance of an image |
| **Dockerfile** | Instructions to build an image |
| **Registry** | Storage for images (e.g. DockerHub) |
| **Volume** | Persistent storage outside the container |

---

## 2. Installing Docker

### Windows / macOS
Download and install **Docker Desktop**:  
👉 https://www.docker.com/products/docker-desktop

### Ubuntu / Debian Linux
```bash
sudo apt update
sudo apt install docker.io -y
sudo systemctl start docker
sudo systemctl enable docker
sudo usermod -aG docker $USER   # run docker without sudo
```

### Verify installation
```bash
docker --version
docker run hello-world
```

---

## 3. Core Concepts

### Image vs Container
```
Dockerfile  →  docker build  →  Image  →  docker run  →  Container
```

- An **image** is like a recipe — it doesn't do anything on its own.
- A **container** is the dish being cooked — it's live and running.
- You can run **multiple containers** from the same image.

### Port Mapping
```
-p HOST_PORT:CONTAINER_PORT
-p 8500:5000   →   localhost:8500 on your machine → port 5000 inside the container
```

---

## 4. Dockerfile

A `Dockerfile` defines how to build your image. Here is a full example for a Flask app:

```dockerfile
# Base image
FROM python:3.11-slim

# Set working directory inside container
WORKDIR /app

# Copy requirements first (for layer caching)
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the app
COPY . .

# Expose the port Flask runs on
EXPOSE 5000

# Command to run the app
CMD ["python", "app.py"]
```

### Important — Bind to 0.0.0.0 in Flask
Your `app.py` must bind to `0.0.0.0`, not `127.0.0.1`, for Docker port mapping to work:

```python
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
```

### .dockerignore
Create a `.dockerignore` file to exclude unnecessary files from the image:

```
__pycache__/
*.pyc
*.pyo
.env
.git
venv/
node_modules/
```

---

## 5. Building Images

```bash
# Basic build (uses Dockerfile in current directory)
docker build -t username/imagename .

# Build with a specific tag/version
docker build -t username/imagename:v1.0 .

# Build from a different directory
docker build -t username/imagename -f /path/to/Dockerfile .

# Build without using cache
docker build --no-cache -t username/imagename .
```

**Your command:**
```bash
docker build -t tweakster24/table .
```

---

## 6. Running Containers

```bash
# Run a container (foreground)
docker run -p 8500:5000 tweakster24/table

# Run in detached/background mode
docker run -d -p 8500:5000 tweakster24/table

# Run with a custom name
docker run --name myflaskapp -d -p 8500:5000 tweakster24/table

# Run with environment variables
docker run -e DEBUG=true -p 8500:5000 tweakster24/table

# Run and auto-remove container after exit
docker run --rm -p 8500:5000 tweakster24/table

# Run with a mounted volume
docker run -v $(pwd)/data:/app/data -p 8500:5000 tweakster24/table

# Run interactively (open a shell)
docker run -it tweakster24/table bash
```

| Flag | Meaning |
|------|---------|
| `-d` | Detached mode (runs in background) |
| `-p` | Port mapping `host:container` |
| `--name` | Give the container a custom name |
| `-e` | Set environment variable |
| `-v` | Mount a volume |
| `--rm` | Remove container automatically after it stops |
| `-it` | Interactive terminal |

---

## 7. Managing Containers

### View containers
```bash
# Show running containers
docker ps

# Show all containers (including stopped)
docker ps -a

# Show container IDs only
docker ps -q
```

### Start / Stop / Restart
```bash
docker stop <container_id>
docker start <container_id>
docker restart <container_id>
```

### Remove containers
```bash
# Remove a stopped container
docker rm <container_id>

# Remove a running container forcefully
docker rm -f <container_id>

# Remove all stopped containers
docker container prune
```

### Logs
```bash
# View logs
docker logs <container_id>

# Follow live logs (like tail -f)
docker logs -f <container_id>

# Show last 50 lines
docker logs --tail 50 <container_id>
```

### Execute commands inside a running container
```bash
# Open an interactive shell
docker exec -it <container_id> bash

# Run a single command
docker exec <container_id> python --version

# Open shell if bash is unavailable
docker exec -it <container_id> sh
```

### Monitor resource usage
```bash
docker stats
docker stats <container_id>
```

---

## 8. Managing Images

```bash
# List all local images
docker images

# Detailed image info
docker inspect tweakster24/table

# View image layer history
docker history tweakster24/table

# Tag an image with a new name or version
docker tag tweakster24/table tweakster24/table:v2.0

# Remove an image
docker rmi tweakster24/table

# Remove unused images
docker image prune

# Remove ALL unused images
docker image prune -a
```

---

## 9. Volumes & Persistent Data

Containers are **stateless** — data inside them is lost when they stop. Volumes solve this.

```bash
# Create a named volume
docker volume create mydata

# List volumes
docker volume ls

# Inspect a volume
docker volume inspect mydata

# Remove a volume
docker volume rm mydata

# Remove all unused volumes
docker volume prune
```

### Using volumes when running a container
```bash
# Bind mount — link a host folder to a container folder
docker run -v /host/folder:/container/folder tweakster24/table

# Named volume
docker run -v mydata:/app/data tweakster24/table

# Read-only mount
docker run -v /host/folder:/container/folder:ro tweakster24/table
```

---

## 10. Environment Variables

```bash
# Pass a single variable
docker run -e SECRET_KEY=abc123 tweakster24/table

# Pass multiple variables
docker run -e DEBUG=true -e PORT=5000 tweakster24/table

# Load from a .env file
docker run --env-file .env tweakster24/table
```

### Sample `.env` file
```env
SECRET_KEY=mysecretkey
DEBUG=false
DATABASE_URL=sqlite:///data.db
```

---

## 11. DockerHub — Push & Pull

DockerHub is the default public registry for Docker images.

### Login
```bash
docker login
# or with username directly
docker login -u tweakster24
```
> You will be prompted for your DockerHub password or access token.

### Push an image to DockerHub
```bash
# Image name must match: username/repo-name
docker push tweakster24/table

# Push a specific version tag
docker push tweakster24/table:v1.0

# Push all tags
docker push tweakster24/table --all-tags
```

### Pull an image from DockerHub
```bash
# Pull your own image
docker pull tweakster24/table

# Pull a specific version
docker pull tweakster24/table:v1.0

# Pull an official image (no username prefix)
docker pull nginx
docker pull python:3.11-slim
docker pull ubuntu:22.04
```

### Search DockerHub from the terminal
```bash
docker search flask
docker search nginx
```

### Logout
```bash
docker logout
```

---

## 12. Docker Networking

```bash
# List networks
docker network ls

# Create a custom network
docker network create mynetwork

# Run container on a custom network
docker run --network mynetwork tweakster24/table

# Inspect a network
docker network inspect mynetwork

# Connect a running container to a network
docker network connect mynetwork <container_id>

# Disconnect
docker network disconnect mynetwork <container_id>

# Remove a network
docker network rm mynetwork
```

> Containers on the same custom network can reach each other by **container name** instead of IP.

---

## 13. Docker System Cleanup

```bash
# Remove stopped containers
docker container prune

# Remove unused images
docker image prune

# Remove unused volumes
docker volume prune

# Remove everything unused (containers + images + networks)
docker system prune

# ⚠️ Remove EVERYTHING including unused images (aggressive)
docker system prune -a

# Check disk usage
docker system df
```

---

## 14. Real-World Workflow — Flask App

This is the exact workflow for your `tweakster24/table` Flask app:

### Step 1 — Write the Dockerfile
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

### Step 2 — Build the image
```bash
docker build -t tweakster24/table .
```

### Step 3 — Test locally
```bash
docker run -p 8500:5000 tweakster24/table
```
Open your browser at: `http://localhost:8500`

### Step 4 — Run in background
```bash
docker run -d --name tableapp -p 8500:5000 tweakster24/table
```

### Step 5 — Check logs
```bash
docker logs -f tableapp
```

### Step 6 — Login to DockerHub
```bash
docker login -u tweakster24
```

### Step 7 — Push to DockerHub
```bash
docker push tweakster24/table
```

### Step 8 — Pull on any other machine
```bash
docker pull tweakster24/table
docker run -p 8500:5000 tweakster24/table
```

---

## 15. Quick Reference Cheat Sheet

### Images
| Command | Description |
|---------|-------------|
| `docker build -t name .` | Build image from Dockerfile |
| `docker images` | List local images |
| `docker rmi name` | Remove image |
| `docker tag old new:tag` | Tag an image |
| `docker image prune -a` | Remove all unused images |

### Containers
| Command | Description |
|---------|-------------|
| `docker run -p h:c name` | Run container with port mapping |
| `docker run -d name` | Run in detached/background mode |
| `docker ps` | List running containers |
| `docker ps -a` | List all containers |
| `docker stop id` | Stop container |
| `docker rm id` | Remove container |
| `docker logs -f id` | Follow container logs |
| `docker exec -it id bash` | Open shell in container |
| `docker stats` | Live resource usage |

### DockerHub
| Command | Description |
|---------|-------------|
| `docker login` | Log in to DockerHub |
| `docker push username/name` | Push image to DockerHub |
| `docker pull username/name` | Pull image from DockerHub |
| `docker search term` | Search DockerHub |
| `docker logout` | Log out |

### Volumes
| Command | Description |
|---------|-------------|
| `docker volume create name` | Create a volume |
| `docker volume ls` | List volumes |
| `docker volume rm name` | Remove volume |
| `docker run -v host:cont img` | Mount a volume |

### Cleanup
| Command | Description |
|---------|-------------|
| `docker system prune` | Remove unused resources |
| `docker system prune -a` | Remove ALL unused resources |
| `docker system df` | Show disk usage |

---

> **Tip:** Use `docker --help` or `docker <command> --help` to explore any command in detail.  
> **Docs:** https://docs.docker.com