FROM debian:bookworm-slim AS builder

# Install build dependencies for ldmud
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    autoconf \
    automake \
    bison \
    pkg-config \
    git \
    ca-certificates \
    libssl-dev \
    libpcre3-dev \
    libjson-c-dev \
    && rm -rf /var/lib/apt/lists/*

# Clone and build ldmud, pinned so that a rebuild cannot change the driver
ARG LDMUD_VERSION=3.6.8
WORKDIR /build
RUN git clone --depth 1 --branch "$LDMUD_VERSION" https://github.com/ldmud/ldmud.git

WORKDIR /build/ldmud/src
RUN ./autogen.sh \
    && ./configure \
        --prefix=/usr/local \
        --enable-compat \
    && make \
    && make install

# --- Runtime stage ---
FROM debian:bookworm-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    libssl3 \
    libpcre3 \
    libjson-c5 \
    && rm -rf /var/lib/apt/lists/*

# Copy the built driver
COPY --from=builder /usr/local/bin/ldmud /usr/local/bin/ldmud

# Create mud user with uid 1000 (matches host user for bind mount permissions)
RUN useradd -u 1000 -m -d /mud -s /bin/bash mud

# Set up mudlib directory
WORKDIR /mud
RUN mkdir -p /mud/lib /mud/lib/log /mud/lib/players

# Copy mudlib and config (provided via context or volume)
COPY --chown=mud:mud mudlib/ /mud/lib/
COPY --chown=mud:mud config/ldmud.conf /mud/ldmud.conf

RUN chown -R mud:mud /mud

USER mud

EXPOSE 4000

# Look for a listening socket on port 4000 (hex 0FA0, state 0A) instead of
# connecting: every connection makes the game create a player object.
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD grep -qE ':0FA0 [0-9A-F:]+ 0A ' /proc/net/tcp /proc/net/tcp6 || exit 1

CMD ["ldmud", "--args", "/mud/ldmud.conf"]
