# Jenkins LTS + Python + outils DevSecOps (Docker CLI, kubectl, Trivy)
FROM jenkins/jenkins:lts-jdk17

ARG DOCKER_VERSION=27.3.1
ARG KUBECTL_VERSION=v1.37.4
ARG TRIVY_VERSION=0.58.1

USER root

RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 python3-pip python3-venv curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Docker CLI seul (le d??mon est celui de Docker Desktop, via /var/run/docker.sock)
RUN curl -fsSL "https://download.docker.com/linux/static/stable/x86_64/docker-${DOCKER_VERSION}.tgz" \
    | tar -xz --strip-components=1 -C /usr/local/bin docker/docker

# kubectl
RUN curl -fsSL -o /usr/local/bin/kubectl "https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/amd64/kubectl" \
    && chmod +x /usr/local/bin/kubectl

# Trivy : binaire copie depuis image officielle
COPY --from=aquasec/trivy:0.58.1 /usr/local/bin/trivy /usr/local/bin/trivy
