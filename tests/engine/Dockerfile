# The server image the live server uses, plus the TestPlayer plugin.
#
# TestPlayer is still an open NWNX pull request:
#   https://github.com/nwnxee/unified/pull/1923
# so it's built here from a pinned commit. Once it ships in an NWNX release,
# this file can go and the tests can use the plain image.
#
# Keep NWNX_COMMIT in step with the image tag in docker-compose-dev.yml.
ARG NWNX_TAG=2f732e7
# The same Debian and compiler the pinned image was built with. A plugin built
# on anything newer won't load in it. Buster is retired, hence the archive.
FROM debian:buster-slim AS build
RUN echo 'deb http://archive.debian.org/debian buster main' > /etc/apt/sources.list \
 && echo 'deb http://archive.debian.org/debian-security buster/updates main' >> /etc/apt/sources.list \
 && apt-get -o Acquire::Check-Valid-Until=false update \
 && apt-get install -y --no-install-recommends ca-certificates cmake g++-7 git libssl-dev make
ENV CC=gcc-7 CXX=g++-7
ARG NWNX_COMMIT=2f732e7f5e278e4de848d119bf3689dc928f2ab2
ARG TESTPLAYER_COMMIT=5a8ecfe3ec2fdc233ac1db050669bc23302423a1
WORKDIR /nwnx
RUN git init -q . \
 && git remote add origin https://github.com/nwnxee/unified.git \
 && git fetch -q --depth 1 origin $NWNX_COMMIT \
 && git checkout -q FETCH_HEAD \
 && git fetch -q --depth 1 origin $TESTPLAYER_COMMIT \
 && git checkout -q FETCH_HEAD -- Plugins/TestPlayer
COPY old-nwnx.sed /tmp/
RUN sed -i -f /tmp/old-nwnx.sed Plugins/TestPlayer/TestPlayer.cpp
RUN cmake -S . -B build -DCMAKE_BUILD_TYPE=RelWithDebInfo > /tmp/cmake.log 2>&1 || (tail -40 /tmp/cmake.log; false)
RUN cmake --build build --target TestPlayer -j 12
RUN mkdir /out && find . -name 'NWNX_TestPlayer.so' -exec cp {} /out/ \; && ls -l /out/NWNX_TestPlayer.so

FROM nwnxee/unified:${NWNX_TAG}
COPY --from=build /out/NWNX_TestPlayer.so /nwn/nwnx/
