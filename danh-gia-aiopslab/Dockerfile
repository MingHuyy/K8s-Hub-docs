# Runner for AIOpsLab (microsoft/AIOpsLab) against lab1. Build context: a clone of AIOpsLab at the
# commit named in README.md, with aiopslab-applications at the submodule commit it pins.
#   docker build -t aiopslab-runner -f danh-gia-aiopslab/Dockerfile <AIOpsLab clone>
FROM python:3.11-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends curl ca-certificates \
 && rm -rf /var/lib/apt/lists/*

# kubectl of the cluster's version; Helm for the SocialNetwork chart.
ARG KUBECTL_VERSION=v1.37.0
ARG HELM_VERSION=v3.19.0
RUN curl -fsSLo /usr/local/bin/kubectl https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/amd64/kubectl \
 && chmod +x /usr/local/bin/kubectl \
 && curl -fsSL https://get.helm.sh/helm-${HELM_VERSION}-linux-amd64.tar.gz | tar -xz -C /tmp \
 && mv /tmp/linux-amd64/helm /usr/local/bin/helm

# AIOpsLab's own dependencies from its poetry.lock, without the LLM-client group (CUDA, vLLM...).
RUN pip install --no-cache-dir "poetry>=2.1,<3"
WORKDIR /aiopslab
COPY pyproject.toml poetry.lock ./
RUN poetry config virtualenvs.create false \
 && poetry install --no-root --without clients,dev --no-interaction
