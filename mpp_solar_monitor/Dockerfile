ARG BUILD_FROM
FROM $BUILD_FROM

# Set environment variables
ENV LANG C.UTF-8

# Install system packages
RUN apk add --no-cache \
    python3 \
    py3-pip \
    py3-setuptools \
    py3-wheel \
    python3-dev \
    build-base \
    linux-headers \
    libusb-dev \
    eudev-dev \
    git

# Install Python packages
RUN pip3 install --no-cache-dir \
    pyserial \
    paho-mqtt \
    mpp-solar \
    pyusb \
    hidapi

# Create app directory
WORKDIR /app

# Copy scripts
COPY run.sh /app/
COPY mpp_monitor.py /app/
RUN chmod a+x /app/run.sh

# Labels
LABEL \
    io.hass.name="MPP Solar Monitor" \
    io.hass.description="Monitor MPP Solar inverters and publish to MQTT" \
    io.hass.arch="${BUILD_ARCH}" \
    io.hass.type="addon" \
    io.hass.version="1.0.2" \
    maintainer="MPP Solar Community"

# Set working directory
WORKDIR /app

CMD [ "./run.sh" ]