ARG WM_IMAGE=ghcr.io/windmill-labs/windmill:1.899.0@sha256:a3877997739da0413f3ca64170a36b0adef9a7ed0b334601ef2768cec45bfd38

FROM ${WM_IMAGE}

USER root
RUN apt-get update && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

ENV DAILY_DASH_HOME=/opt/daily-dash
ENV DAILY_DASH_BIN=/opt/daily-dash/.venv/bin/daily-dash

# The private data repository is bind-mounted from the host and owned by a
# different uid than the container user, so git refuses to operate on it
# ("dubious ownership"). Windmill job processes get a sanitized environment
# and HOME, so this must be a system-level git config baked into the image —
# env vars or a container-local .gitconfig are not visible to jobs and are
# lost on every rebuild.
RUN git config --system --add safe.directory /data/daily-dash-data

WORKDIR /opt/daily-dash

COPY pyproject.toml uv.lock README.md .python-version ./
COPY src ./src
COPY config ./config
COPY assets /opt/daily-dash/assets

RUN uv sync \
    --frozen \
    --no-dev \
    --python 3.12

# Dedicated shell/Python jobs do not use Go, Docker, Helm,
# Kubernetes, AWS, npm or bundled
# example dependency caches. Removing them removes their vulnerable copies;
# it does not suppress scanner findings. Windmill, nsjail, bash and uv remain.
RUN rm -rf /usr/local/aws-cli /usr/local/bin/aws /usr/local/bin/aws_completer \
      /usr/lib/node_modules/npm /usr/bin/npm /usr/bin/npx \
      /usr/local/bin/npm /usr/local/bin/npx \
      /usr/local/go /usr/local/bin/docker /usr/local/bin/helm \
      /kubectl /usr/local/bin/kubectl /usr/local/bin/crane \
      /tmp/windmill/cache_nomount /tmp/windmill/cache/uv \
    && uv cache clean
WORKDIR /tmp
