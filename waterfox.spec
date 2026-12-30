%global mozappdir        /usr/lib/%{name}

# Waterfox does not make releases of translations, it is included as a link within the source tree
# pull the latest commit from the translations main branch
%global commit_l10n      65aeb6f9468f239968e2ef19408858acbc8d3955

# --- build options (mirror of the PKGBUILD's _build_* variables)
%ifarch x86_64 znver1
%bcond_without pgo
%else
%bcond_with pgo
%endif
%bcond_with lto
%global _build_limit_cores    auto
# number, or "auto" (RAM/CPU heuristic)


%global _pgo_cache  %{_sourcedir}

%define debug_package %{nil}

Name:           waterfox
Version:        6.7.11
Release:        1
Summary:        Waterfox, a privacy conscious web browser
License:        MPL-2.0
URL:            https://www.waterfox.com/
Vendor:         BrowserWorks
Source0:       https://github.com/BrowserWorks/waterfox/archive/refs/tags/%{version}.tar.gz#/%{name}-%{version}.tar.gz
Source1:        https://github.com/BrowserWorks/l10n/archive/%{commit_l10n}.tar.gz#/%{name}-l10n-%{commit_l10n}.tar.gz
Source2:        %{name}.desktop


BuildRequires:  clang
BuildRequires:  lld
BuildRequires:  llvm
BuildRequires:  cargo
BuildRequires:	rust-packaging
BuildRequires:  rustfmt
BuildRequires:  make
BuildRequires:  cbindgen
BuildRequires:  mesa
BuildRequires:  fontconfig
BuildRequires:  diffutils
BuildRequires:  git
BuildRequires:  imake
BuildRequires:  mercurial
BuildRequires:  nasm
BuildRequires:  nodejs
BuildRequires:  python%{pyver}dist(setuptools)
BuildRequires:  python%{pyver}dist(pyyaml)
BuildRequires:  python%{pyver}dist(psutil)
BuildRequires:  unzip
BuildRequires:  zip
BuildRequires:  wasi-libc
BuildRequires:  wasi-libcxx
BuildRequires:  wasi-compiler-rt
BuildRequires:  pkgconfig(alsa)
BuildRequires:  pkgconfig(aom)
BuildRequires:  pkgconfig(dbus-1)
BuildRequires:  pkgconfig(egl)
BuildRequires:  pkgconfig(gl)
BuildRequires:  pkgconfig(gtk+-3.0)
BuildRequires:  pkgconfig(jack)
BuildRequires:  pkgconfig(libpulse)
BuildRequires:  pkgconfig(x11)
BuildRequires:  pkgconfig(libpng)
BuildRequires:  pkgconfig(libevent)
BuildRequires:  pkgconfig(icu-i18n)
BuildRequires:  pkgconfig(dav1d)
BuildRequires:  pkgconfig(gbm)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(libffi)
BuildRequires:  pkgconfig(libjpeg)
BuildRequires:  pkgconfig(libpipewire-0.3)
BuildRequires:  pkgconfig(libwebp)
BuildRequires:  pkgconfig(libwebpdemux)
BuildRequires:  pkgconfig(pixman-1)
BuildRequires:  pkgconfig(vpx)
BuildRequires:  pkgconfig(zlib)
BuildRequires:  pkgconfig(webrtc-audio-processing-1)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(xt)
BuildRequires:  pkgconfig(pango)
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  pkgconfig(xfixes)
BuildRequires:  pkgconfig(xrandr)
BuildRequires:  pkgconfig(xcomposite)
BuildRequires:  pkgconfig(xcursor)
BuildRequires:  pkgconfig(xdamage)
BuildRequires:  pkgconfig(xi)
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(wayland-protocols)


%if %{with pgo}
BuildRequires:  dbus
BuildRequires:  dbus-daemon
BuildRequires:  xlibre-xvfb
BuildRequires:  xauth
BuildRequires:  pkgconfig(xkbcomp)
BuildRequires:  util-linux
%endif

Requires:       shared-mime-info

Recommends:     hunspell-dictionary
Recommends:     libnotify
Recommends:     NetworkManager
Recommends:     speech-dispatcher
Recommends:     xdg-desktop-portal

# Waterfox bundles private libraries that must not satisfy other packages
%global __provides_exclude_from ^%{mozappdir}/.*\.so.*$
# Bundled libonnxruntime has no provider; same exclusion upstream uses.
%global __requires_exclude_from ^%{mozappdir}/.*/libonnxruntime\.so$

#-----------------------------------------------------------------------------
%description
Waterfox is a customizable, privacy conscious web browser based on Firefox.


%prep
%autosetup -n %{name}-%{version} -p1

# --- l10n: replace the empty gitlink directory with the pinned checkout
tar -xzf %{SOURCE1}
rm -rf waterfox/browser/locales
ln -sfn ../../l10n-%{commit_l10n} waterfox/browser/locales

# --- version
echo "%{version}" > browser/config/version_display.txt

# --- base mozconfig (PGO/jobs are appended in %build
cat > %{_builddir}/mozconfig.base <<'EOF'
ac_add_options --enable-application=browser
ac_add_options --disable-artifact-builds
mk_add_options MOZ_OBJDIR=@OBJDIR@

ac_add_options --prefix=/usr
ac_add_options --enable-release
ac_add_options --enable-hardening
ac_add_options --enable-rust-simd
ac_add_options --enable-wasm-simd
ac_add_options --enable-linker=lld
ac_add_options --disable-elf-hack
ac_add_options --disable-bootstrap
ac_add_options --with-wasi-sysroot=/usr/wasm32-wasip1

# Branding
ac_add_options --with-app-basename=Waterfox
ac_add_options --with-app-name=waterfox
ac_add_options --with-branding=waterfox/browser/branding
ac_add_options --enable-update-channel=esr
ac_add_options --with-unsigned-addon-scopes=app,system
ac_add_options --allow-addon-sideload
export MOZILLA_OFFICIAL=1
export MOZ_APP_REMOTINGNAME=waterfox
export MOZ_REQUIRE_SIGNING=

# Features
ac_add_options --enable-alsa
ac_add_options --enable-jack
ac_add_options --enable-jxl
ac_add_options --enable-proxy-bypass-protection
ac_add_options --enable-pulseaudio
ac_add_options --enable-sandbox
ac_add_options --enable-unverified-updates
ac_add_options --enable-webrtc
ac_add_options --disable-crashreporter
ac_add_options --disable-default-browser-agent
ac_add_options --disable-parental-controls
ac_add_options --disable-tests
ac_add_options --disable-updater

# System libraries
ac_add_options --with-system-av1
ac_add_options --with-system-icu
ac_add_options --with-system-libevent
ac_add_options --with-system-png
ac_add_options --with-system-ffi
ac_add_options --with-system-gbm
ac_add_options --with-system-jpeg
ac_add_options --with-system-libdrm
ac_add_options --with-system-libvpx
#ac_add_options --with-system-nspr
#ac_add_options --with-system-nss
ac_add_options --with-system-pipewire
ac_add_options --with-system-pixman
ac_add_options --with-system-webp
ac_add_options --with-system-zlib

# Telemetry disabled by default
mk_add_options MOZ_DATA_REPORTING=0
mk_add_options MOZ_SERVICES_HEALTHREPORT=0
mk_add_options MOZ_TELEMETRY_REPORTING=0

# Debugging
ac_add_options --disable-debug
ac_add_options --disable-debug-symbols
ac_add_options --disable-debug-js-modules
ac_add_options --enable-strip
ac_add_options --enable-install-strip
export STRIP_FLAGS="--strip-debug --strip-unneeded"

# Optimization
ac_add_options --enable-optimize
ac_add_options OPT_LEVEL="2"
ac_add_options RUSTC_OPT_LEVEL="2"

# Toolchain
export AR=llvm-ar
export CC=clang
export CXX=clang++
export NM=llvm-nm
export RANLIB=llvm-ranlib

# Prevent PGO profiling error (source-repo.h has no preprocessor directives)
export MOZ_INCLUDE_SOURCE_INFO=
EOF
# Set architecture specific options
%ifarch x86_64 znver1
cat > %{_builddir}/mozconfig.base <<'EOF'
ac_add_options --enable-eme=widevine
END
%endif

sed -i -e "s|@OBJDIR@|%{_builddir}/%{name}-%{version}/obj|" %{_builddir}/mozconfig.base

%if %{with lto}
cat >> %{_builddir}/mozconfig.base <<'EOF'
ac_add_options --enable-lto=cross,full
EOF
%endif


%build
_ver=%{version}

# Common environment
export MACH_BUILD_PYTHON_NATIVE_PACKAGE_SOURCE=none
export RUSTUP_TOOLCHAIN=unset
export MOZBUILD_STATE_PATH=%{_builddir}/mozbuild
export MOZ_NOSPAM=1
export XDG_RUNTIME_DIR=%{_builddir}/xdg-runtime
mkdir -p -m 700 "$XDG_RUNTIME_DIR"

if [ -n "$SOURCE_DATE_EPOCH" ]; then
    export MOZ_BUILD_DATE=$(date -u -d "@$SOURCE_DATE_EPOCH" +%%Y%%m%%d%%H%%M%%S)
else
    export MOZ_BUILD_DATE=$(date -u +%%Y%%m%%d%%H%%M%%S)
fi

# Gecko wants -D_FORTIFY_SOURCE=2 (malloc_usable_size), and -fexceptions breaks
# the build (https://bugzilla.mozilla.org/show_bug.cgi?id=1896066).
_fcflags=$(echo " %{optflags}" \
    | sed -e 's/ -D_FORTIFY_SOURCE=3/ -D_FORTIFY_SOURCE=2/g' \
          -e 's/ -fexceptions//g' \
          -e 's/ -g[^ ]*//g')
CFLAGS="$_fcflags"
CXXFLAGS="$_fcflags"
export CFLAGS CXXFLAGS

set -- env GDK_BACKEND=x11 WAYLAND_DISPLAY= xvfb-run -s "-screen 0 1920x1080x24 -nolisten local"

# PGO/LTO need more open files
ulimit -n 4096


# --- build parallelism
# (Arch's helper compared megabytes against a per-socket core count; this one
#  uses total online CPUs and ~2 GiB of available RAM per job.)
_njobs=""
case "%{_build_limit_cores}" in
    a*)
        _mem=$(awk '/^MemAvailable:/ {print int($2/1024)}' /proc/meminfo)
        _cores=$(getconf _NPROCESSORS_ONLN 2>/dev/null || echo 1)
        _njobs=$(( _mem / 2048 ))
        [ "$_njobs" -gt $(( _cores - 1 )) ] && _njobs=$(( _cores - 1 ))
        [ "$_njobs" -lt 1 ] && _njobs=1
        ;;
    ''|mach) ;;
    *)
        _njobs=%{_build_limit_cores}
        _threads=$(getconf _NPROCESSORS_ONLN 2>/dev/null || echo 1)
        [ "$_njobs" -gt "$_threads" ] && _njobs=$_threads
        [ "$_njobs" -lt 1 ] && _njobs=1
        ;;
esac

cp %{_builddir}/mozconfig.base .mozconfig
if [ -n "$_njobs" ]; then
    printf 'mk_add_options MOZ_PARALLEL_BUILD=%s\n' "$_njobs" >> .mozconfig
fi

# --- 3-tier PGO
if [ %{_build_pgo} = 1 ]; then
    _pkgver_prof=""
    _old_profdata=$(ls -1 %{_pgo_cache}/%{name}-*-merged.profdata 2>/dev/null | sort -rV | head -1)
    if [ -n "$_old_profdata" ]; then
        _pkgver_prof=$(basename "$_old_profdata" \
            | sed -E 's&^[^0-9]+-([0-9.]+)-merged\.profdata$&\1&')
    fi

    # new major version -> never reuse
    if [ "${_pkgver_prof%%.*}" != "${_ver%%.*}" ]; then
        _pgo_reuse=0
        _pkgver_prof="$_ver"
    else
        _tmp_old=$(echo "$_pkgver_prof" | cut -d. -f2)
        _tmp_new=$(echo "$_ver" | cut -d. -f2)
        if [ "${_tmp_new:-0}" -gt "${_tmp_old:-0}" ]; then
            _pgo_reuse=0
            _pkgver_prof="$_ver"
        fi
    fi

    _old_profdata=%{_pgo_cache}/%{name}-${_pkgver_prof}-merged.profdata
    _old_jarlog=%{_pgo_cache}/%{name}-${_pkgver_prof}-jarlog

    if [ %{_build_pgo_reuse} = 1 ]; then
        if [ -s "$_old_profdata" ]; then
            echo "Restoring old profile data."
            cp -f "$_old_profdata" merged.profdata
        fi
        if [ -s "$_old_jarlog" ]; then
            echo "Restoring old jar log."
            cp -f "$_old_jarlog" jarlog
        fi
    fi

    if [ "${_pgo_reuse:-1}" = 1 ] || [ ! -s merged.profdata ]; then
        echo "Building instrumented browser..."
        cat >> .mozconfig <<'EOF'
ac_add_options --enable-profile-generate=cross
export MOZ_ENABLE_FULL_SYMBOLS=1
EOF
        ./mach build --priority normal

        echo "Profiling instrumented browser..."
        ./mach package

        if [ %{_build_pgo_xvfb} = 1 ]; then
            set -- xvfb-run -s "-screen 0 1920x1080x24 -nolisten local"
        else
            set -- wlheadless-run -c weston --width=1920 --height=1080
        fi

        env LLVM_PROFDATA=llvm-profdata \
            JARLOG_FILE="$PWD/jarlog" \
            LIBGL_ALWAYS_SOFTWARE=true \
            dbus-run-session \
            "$@" -- ./mach python build/pgo/profileserver.py

        echo "Removing instrumented browser..."
        ./mach clobber objdir
    fi
fi

echo "Building browser..."
cp %{_builddir}/mozconfig.base .mozconfig
if [ -n "$_njobs" ]; then
    printf 'mk_add_options MOZ_PARALLEL_BUILD=%s\n' "$_njobs" >> .mozconfig
fi

if [ -s merged.profdata ]; then
    stat -c "Profile data found (%%s bytes)" merged.profdata
    cat >> .mozconfig <<EOF
ac_add_options --enable-profile-use=cross
ac_add_options --with-pgo-profile-path=$PWD/merged.profdata
EOF
    [ -w %{_pgo_cache} ] && cp -f merged.profdata "$_old_profdata"
else
    echo "Profile data not found."
fi

if [ -s jarlog ]; then
    stat -c "Jar log found (%%s bytes)" jarlog
    cat >> .mozconfig <<EOF
ac_add_options --with-pgo-jarlog=$PWD/jarlog
EOF
    [ -w %{_pgo_cache} ] && cp -f jarlog "$_old_jarlog"
else
    echo "Jar log not found."
fi

./mach build --priority normal


%install
export MACH_BUILD_PYTHON_NATIVE_PACKAGE_SOURCE=none
export MOZBUILD_STATE_PATH=%{_builddir}/mozbuild
export MOZ_NOSPAM=1

DESTDIR=%{buildroot} ./mach install

# --- layout
# Same on-disk layout as upstream's prebuilt package: the application lives in
# %{mozappdir}, /usr/bin/waterfox is a plain symlink to the real binary, and a
# marker file tells Waterfox it is a packaged build (in-app updater off).
install -d %{buildroot}%{_bindir}
ln -sf %{mozappdir}/waterfox %{buildroot}%{_bindir}/waterfox

echo "This is a packaged app." > %{buildroot}%{mozappdir}/is-packaged-app

# Replace the duplicate binary mach installs with a compatibility symlink
ln -sfn waterfox %{buildroot}%{mozappdir}/waterfox-bin

# --- default preferences (upstream ships this as package-prefs.js)
install -d %{buildroot}%{mozappdir}/defaults/pref
_ts=${SOURCE_DATE_EPOCH:-$(date +%%s)}
cat > %{buildroot}%{mozappdir}/defaults/pref/package-prefs.js <<EOF
// Disable default browser checking.
pref("browser.shell.checkDefaultBrowser", false);

// Use LANG environment variable to choose locale
pref("intl.locale.requested", "");

// Automatic installation of updates won't work, so disable this
pref("app.update.auto", false);

// Use system-provided dictionaries
pref("spellchecker.dictionary_path", "/usr/share/hunspell");

// Don't disable extensions in the application directory
pref("extensions.autoDisableScopes", 11);

// Enable GNOME Shell search provider
pref("browser.gnome-search-provider.enabled", true);

// Enable JPEG XL images
pref("image.jxl.enabled", true);

// Prevent about:config warning
pref("browser.aboutConfig.showWarning", false);

// Prevent telemetry notification
pref("services.settings.main.search-telemetry-v2.last_check", $_ts);
EOF

# --- GNOME Shell search provider
install -d %{buildroot}%{_datadir}/gnome-shell/search-providers
cat > %{buildroot}%{_datadir}/gnome-shell/search-providers/%{name}.search-provider.ini <<EOF
[Shell Search Provider]
DesktopId=%{name}.desktop
BusName=org.mozilla.%{name}.SearchProvider
ObjectPath=/org/mozilla/%{name}/SearchProvider
Version=2
EOF

# --- desktop file, metainfo, man page
install -D -m 0644 %{SOURCE2} %{buildroot}%{_datadir}/applications/%{name}.desktop

install -D -m 0644 /dev/stdin %{buildroot}%{_datadir}/metainfo/%{name}.metainfo.xml <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<component type="desktop-application">
  <id>waterfox.desktop</id>
  <metadata_license>CC0-1.0</metadata_license>
  <project_license>MPL-2.0</project_license>
  <name>Waterfox</name>
  <summary>A customizable, privacy conscious web browser</summary>
  <description>
    <p>Waterfox is a web browser based on the Gecko engine that tracks Firefox
    ESR security fixes, with telemetry disabled by default.</p>
  </description>
  <launchable type="desktop-id">waterfox.desktop</launchable>
  <url type="homepage">https://www.waterfox.com/</url>
  <developer id="com.waterfox">
    <name>BrowserWorks</name>
  </developer>
  <content_rating type="oars-1.1"/>
</component>
EOF

install -D -m 0644 /dev/stdin %{buildroot}%{_mandir}/man1/%{name}.1 <<'EOF'
.TH WATERFOX 1 "2026-12-26" "waterfox" "User Commands"
.SH NAME
waterfox \- customizable, privacy conscious web browser
.SH SYNOPSIS
.B waterfox
[\fIOPTIONS\fR] [\fIURL\fR]
.SH DESCRIPTION
.B waterfox
is a web browser built on the Gecko engine, tracking Firefox ESR security
fixes and shipping with telemetry disabled by default.
.SH OPTIONS
.TP
.B \-\-new\-window \fIURL\fR
Open \fIURL\fR in a new window.
.TP
.B \-\-new\-tab \fIURL\fR
Open \fIURL\fR in a new tab.
.TP
.B \-\-private\-window \fIURL\fR
Open \fIURL\fR in a private browsing window.
.TP
.B \-\-version
Print the version and exit.
.TP
.B \-h, \-\-help
Print a help message and exit.
.SH FILES
.TP
.I /usr/lib/waterfox/defaults/pref/package-prefs.js
Distribution default preferences.
.TP
.I ~/.waterfox
Per-user profile directory.
.SH SEE ALSO
.BR waterfox \-P
to choose a profile; full command-line help: \fBwaterfox --help\fR.
EOF

# --- icons
for size in 16 22 24 32 48 64 128 256; do
    install -D -m 0644 \
        waterfox/browser/branding/default${size}.png \
        %{buildroot}%{_datadir}/icons/hicolor/${size}x${size}/apps/%{name}.png
done

%files
%license LICENSE
%dir %{mozappdir}
%{mozappdir}/*
%{_bindir}/%{name}
%{_datadir}/applications/%{name}.desktop
%{_mandir}/man1/%{name}.1*
%{_datadir}/metainfo/%{name}.metainfo.xml
%{_datadir}/icons/hicolor/*/apps/%{name}.png
%{_datadir}/gnome-shell/search-providers/%{name}.search-provider.ini
