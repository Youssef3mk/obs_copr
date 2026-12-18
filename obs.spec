# OBS Studio COPR package for Fedora.
#
# Version resolution:
#   1. Resolve the latest stable GitHub release automatically from the
#      /releases/latest redirect. This is what happens when the spec is submitted
#      directly to COPR.
#   2. If GitHub cannot be reached, use a release source tarball already present
#      in the source directory (the normal case when rpmbuild builds from an SRPM
#      without network access), so the version stays identical to the SRPM.
#   3. If neither works, fall back to the pinned version below.
#
# You can also force a version locally:
#   rpmspec --define 'obs_version 33.0.3' obs.spec

%global obs_fallback_version 33.0.3

%if %{undefined obs_version}
%global obs_version %(v=$(curl -fsSL --connect-timeout 5 --max-time 20 -o /dev/null -w '%%{url_effective}' https://github.com/obsproject/obs-studio/releases/latest 2>/dev/null || true); v=${v##*/tag/}; v=${v#v}; if ! echo "$v" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+'; then src=$(find "%{_sourcedir}" -maxdepth 1 -name 'OBS-Studio-*-Sources.tar.gz' -print -quit 2>/dev/null); if [ -n "$src" ]; then v=${src##*/OBS-Studio-}; v=${v%%-Sources.tar.gz}; fi; fi; if echo "$v" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+'; then echo "$v"; else echo "%{obs_fallback_version}"; fi)
%endif

%ifarch %{power64} s390x riscv64
# LuaJIT is not available on these architectures.
%bcond lua_scripting 0
%else
%bcond lua_scripting 1
%endif

%ifarch x86_64
%bcond vpl 1
%else
%bcond vpl 0
%endif

# libx264 is not available in Fedora/COPR repositories. Upstream has no
# ENABLE_X264 switch, so the plugin is disabled in %prep unless requested.
%bcond x264 0

%if "%{__isa_bits}" == "64"
%global lib64_suffix ()(64bit)
%endif
%global libvlc_soversion 5

Name:           obs-studio
Version:        %{obs_version}
Release:        1%{?dist}
Summary:        Open Broadcaster Software Studio

# OBS itself is GPL-2.0-or-later; bundled components have other compatible licenses.
License:        GPL-2.0-or-later and MIT and BSD-2-Clause and BSD-3-Clause and BSL-1.0 and LGPL-2.1-or-later and CC0-1.0 and (CC0-1.0 or OpenSSL or Apache-2.0) and LicenseRef-Fedora-Public-Domain and (BSD-3-Clause or GPL-2.0-only)
URL:            https://obsproject.com/
Source0:        https://github.com/obsproject/obs-studio/releases/download/%{version}/OBS-Studio-%{version}-Sources.tar.gz

ExcludeArch:    %{ix86}

BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  cmake >= 3.28
BuildRequires:  ninja-build
BuildRequires:  pkgconf-pkg-config
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib

BuildRequires:  alsa-lib-devel
BuildRequires:  asio-devel
BuildRequires:  extra-cmake-modules
BuildRequires:  fdk-aac-free-devel
BuildRequires:  ffmpeg-free-devel
BuildRequires:  fontconfig-devel
BuildRequires:  freetype-devel
BuildRequires:  glib2-devel
BuildRequires:  jansson-devel >= 2.5
BuildRequires:  json-devel
BuildRequires:  libcurl-devel
BuildRequires:  libdatachannel-devel >= 0.20
BuildRequires:  libdrm-devel
BuildRequires:  libEGL-devel
BuildRequires:  libGL-devel
BuildRequires:  libglvnd-devel
BuildRequires:  librist-devel
BuildRequires:  srt-devel
BuildRequires:  libuuid-devel
BuildRequires:  libv4l-devel
BuildRequires:  libva-devel
BuildRequires:  libX11-devel
BuildRequires:  libXcomposite-devel
BuildRequires:  libXext-devel
BuildRequires:  libXfixes-devel
BuildRequires:  libXinerama-devel
BuildRequires:  libXrandr-devel
BuildRequires:  libxcb-devel
BuildRequires:  libxkbcommon-devel
%if %{with lua_scripting}
BuildRequires:  luajit-devel
%endif
BuildRequires:  mbedtls-devel
BuildRequires:  nv-codec-headers
%if %{with vpl}
BuildRequires:  libvpl-devel
%endif
BuildRequires:  pciutils-devel
BuildRequires:  pipewire-devel
BuildRequires:  pipewire-jack-audio-connection-kit-devel
BuildRequires:  pulseaudio-libs-devel
BuildRequires:  python3-devel
BuildRequires:  libqrcodegencpp-devel
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtsvg-devel
BuildRequires:  qt6-qtwayland-devel
BuildRequires:  rnnoise-devel
BuildRequires:  simde-devel
BuildRequires:  speexdsp-devel
BuildRequires:  swig
BuildRequires:  systemd-devel
BuildRequires:  uthash-devel
BuildRequires:  wayland-devel
BuildRequires:  websocketpp-devel
%if %{with x264}
BuildRequires:  x264-devel
%endif
BuildRequires:  zlib-devel

Requires:       %{name}-libs%{?_isa} = %{version}-%{release}
Requires:       /usr/bin/ffmpeg
Recommends:     openh264%{?_isa}
# Ensure QtWayland is installed when libwayland-client is installed.
Requires:      (qt6-qtwayland%{?_isa} if libwayland-client%{?_isa})
Requires:       hicolor-icon-theme

# The browser plugin requires Fedora-specific CEF integration patches and is
# intentionally disabled in this spec. Obsolete the old Fedora subpackage.
Obsoletes:      %{name}-plugin-browser < %{version}-%{release}

# Modified/bundled sources which cannot be cleanly unbundled.
Provides:       bundled(decklink-sdk)
Provides:       bundled(blake2)
Provides:       bundled(json11)
Provides:       bundled(libcaption)
Provides:       bundled(rnnoise)
Provides:       bundled(librtmp)
Provides:       bundled(libnsgif)

%description
Open Broadcaster Software is free and open source
software for video recording and live streaming.

%package libs
Summary:        Open Broadcaster Software Studio libraries

%description libs
Library files and plugins for Open Broadcaster Software.

%files libs
%license COPYING
%license .fedora-rpm/licenses/*
%{_libdir}/obs-modules/
%{_libdir}/obs-scripting/
%exclude %{_libdir}/obs-modules/core/vlc-video.so*
%{_libdir}/*.so
%{_libdir}/*.so.*

%package devel
Summary:        Open Broadcaster Software Studio header files
Requires:       %{name}-libs%{?_isa} = %{version}-%{release}
Requires:       simde-devel

%description devel
Header files and development files for Open Broadcaster Software.

%files devel
%{_libdir}/cmake/libobs/
%{_libdir}/cmake/obs-frontend-api/
%{_libdir}/cmake/obs-websocket-api/
%{_libdir}/pkgconfig/libobs.pc
%{_libdir}/pkgconfig/obs-frontend-api.pc
%{_includedir}/obs/

%package plugin-vlc-video
Summary:        Open Broadcaster Software Studio - VLC-based video plugin
BuildRequires:  vlc-devel
# libvlc is dlopen()ed by the plugin.
Requires:       libvlc.so.%{libvlc_soversion}%{?lib64_suffix}
Requires:       %{name}%{?_isa} = %{version}-%{release}
Supplements:    %{name}%{?_isa}

%description plugin-vlc-video
This package contains the plugin for using VLC to embed video
as an overlay in a video stream or recording.

%files plugin-vlc-video
%{_libdir}/obs-modules/core/vlc-video.so*
%{_datadir}/obs/obs-modules/core/vlc-video/

%prep
%setup -q -n obs-studio-%{version}-sources

# Collect license files for bundled dependencies.
mkdir -p .fedora-rpm/licenses/deps .fedora-rpm/licenses/plugins
cp plugins/obs-filters/rnnoise/COPYING .fedora-rpm/licenses/deps/rnnoise-COPYING
cp plugins/obs-websocket/LICENSE .fedora-rpm/licenses/plugins/obs-websocket-LICENSE
cp plugins/obs-outputs/librtmp/COPYING .fedora-rpm/licenses/deps/librtmp-COPYING
cp deps/json11/LICENSE.txt .fedora-rpm/licenses/deps/json11-LICENSE.txt
cp deps/libcaption/LICENSE.txt .fedora-rpm/licenses/deps/libcaption-LICENSE.txt
cp plugins/obs-qsv11/QSV11-License-Clarification-Email.txt .fedora-rpm/licenses/plugins/QSV11-License-Clarification-Email.txt
cp deps/blake2/LICENSE.blake2 .fedora-rpm/licenses/deps/
cp libobs/graphics/libnsgif/LICENSE.libnsgif .fedora-rpm/licenses/deps/
cp plugins/decklink/LICENSE.decklink-sdk .fedora-rpm/licenses/deps/
cp plugins/obs-qsv11/obs-qsv11-LICENSE.txt .fedora-rpm/licenses/plugins/

%if ! %{with x264}
# libx264 is not available in Fedora/COPR. Disable the plugin by making its
# CMakeLists empty; add_core_module() will then mark it as unavailable.
mv plugins/obs-x264/CMakeLists.txt plugins/obs-x264/CMakeLists.txt.disabled
touch plugins/obs-x264/CMakeLists.txt
%endif

%conf
%cmake -DCMAKE_BUILD_TYPE=RelWithDebInfo \
       -DOBS_VERSION_OVERRIDE=%{version} \
       -DCMAKE_COMPILE_WARNING_AS_ERROR=OFF \
       -DENABLE_AJA=OFF \
       -DENABLE_BROWSER=OFF \
       -DENABLE_JACK=ON \
       -DENABLE_LIBFDK=ON \
       -DENABLE_NVENC=ON \
       -DENABLE_PIPEWIRE=ON \
%if %{with vpl}
       -DENABLE_QSV11=ON \
%else
       -DENABLE_QSV11=OFF \
%endif
%if %{with lua_scripting}
       -DENABLE_SCRIPTING_LUA=ON \
%else
       -DENABLE_SCRIPTING_LUA=OFF \
%endif
       -DOpenGL_GL_PREFERENCE=GLVND

%build
%cmake_build

%install
%cmake_install

# Fix hard-coded /lib in the pkgconfig files and the libobs Cflags.
sed -i -e 's|^libdir=.*|libdir=%{_libdir}|' \
       -e 's|^Cflags: .*|Cflags: -I${includedir} -DHAVE_OBSCONFIG_H|' \
       %{buildroot}%{_libdir}/pkgconfig/libobs.pc
sed -i -e 's|^libdir=.*|libdir=%{_libdir}|' \
       -e 's|^Cflags: .*|Cflags: -I${includedir}|' \
       %{buildroot}%{_libdir}/pkgconfig/obs-frontend-api.pc

find %{buildroot} -name ".keepme" -o -name ".gitkeep" | xargs -r rm -f

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/com.obsproject.Studio.desktop
appstream-util validate-relax --nonet %{buildroot}%{_datadir}/metainfo/*.metainfo.xml

%files
%doc README.rst
%license COPYING
%license frontend/data/license/gplv2.txt
%{_bindir}/obs
%{_bindir}/obs-ffmpeg-mux
%{_bindir}/obs-nvenc-test
%{_datadir}/metainfo/com.obsproject.Studio.metainfo.xml
%{_datadir}/applications/com.obsproject.Studio.desktop
%{_datadir}/icons/hicolor/*/apps/com.obsproject.Studio.*
%{_datadir}/obs/
%exclude %{_datadir}/obs/obs-modules/core/vlc-video/

%changelog
* Fri Dec 18 2026 OBS COPR Build <obs@example.invalid> - %{version}-1
- Package latest upstream OBS Studio release for Fedora
