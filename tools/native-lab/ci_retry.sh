# task NB build retry (the user, 4 Dec 06:15 Brussels, "yes nb retry"): transient GitHub and download errors retry by
# themselves in .github/workflows/native-app.yml. Source this file, then:
#   al_retry_dl "<label>" "<clean-up command between tries>" cmd args...   a download step: 3 tries, 20 s and 60 s pauses
#   al_gh args...                                                          gh with 3 retries (10/30/60 s) ONLY on HTTP 5xx,
#                                                                          429 and network errors; never on another 4xx
# Self-test: bash tools/native-lab/ci_retry.sh --selftest (no network).

al_retry_dl() {
  local label="$1" clean="$2"; shift 2
  local try=1 pause
  for pause in 20 60 0; do
    if "$@"; then return 0; fi
    if [ "$pause" = 0 ]; then echo "::error title=$label::failed 3 times (a download or GitHub problem, not the code: re-run the job)" >&2; return 1; fi
    echo "::warning title=$label::try $try failed; trying again in ${pause}s" >&2
    [ -n "$clean" ] && eval "$clean"
    sleep "${AL_RETRY_SLEEP:-$pause}"; try=$((try + 1))
  done
}

# 0 = transient (retry), 1 = not (a 4xx other than 429, or an error we do not know)
al_transient() {
  local e="$1"
  if printf '%s' "$e" | grep -Eq 'HTTP (5[0-9][0-9]|429)'; then return 0; fi
  if printf '%s' "$e" | grep -Eq 'HTTP 4[0-9][0-9]'; then return 1; fi
  printf '%s' "$e" | grep -Eiq 'connection (reset|refused)|i/o timeout|TLS handshake timeout|dial tcp|no such host|unexpected EOF|context deadline exceeded|timeout awaiting|server closed|broken pipe|network is unreachable|temporary failure in name resolution|stream error' && return 0
  return 1
}

al_gh() {
  local o e r=0 try=1 pause
  o=$(mktemp); e=$(mktemp)
  for pause in 10 30 60 0; do
    r=0; ${AL_GH_BIN:-gh} "$@" > "$o" 2> "$e" || r=$?
    if [ "$r" = 0 ]; then cat "$o"; cat "$e" >&2; rm -f "$o" "$e"; return 0; fi
    cat "$e" >&2
    if [ "$pause" = 0 ] || ! al_transient "$(cat "$e")"; then rm -f "$o" "$e"; return "$r"; fi
    echo "::warning title=gh $1::try $try: $(head -c 200 "$e" | tr '\n' ' '); trying again in ${pause}s" >&2
    sleep "${AL_RETRY_SLEEP:-$pause}"; try=$((try + 1))
  done
}

if [ "${1:-}" = --selftest ]; then
  set -u; AL_RETRY_SLEEP=0; n=0; bad=0
  ok() { if [ "$1" = "$2" ]; then n=$((n + 1)); else echo "FAIL $3 (got $1, want $2)"; bad=1; fi; }
  al_transient 'HTTP 500 (https://api.github.com/repos/x/releases)'; ok $? 0 "500 retries"
  al_transient 'HTTP 502: Bad Gateway'; ok $? 0 "502 retries"
  al_transient 'HTTP 429: rate limit'; ok $? 0 "429 retries"
  al_transient 'HTTP 422: Validation Failed (already_exists)'; ok $? 1 "422 does not retry"
  al_transient 'HTTP 404: Not Found'; ok $? 1 "404 does not retry"
  al_transient 'HTTP 403: connection reset in message'; ok $? 1 "403 wins over network words"
  al_transient 'Post "https://uploads.github.com": dial tcp: i/o timeout'; ok $? 0 "network retries"
  al_transient 'release not found'; ok $? 1 "unknown does not retry"
  T=$(mktemp -d); C="$T/count"
  fake() { local k; k=$(cat "$C" 2>/dev/null || echo 0); k=$((k + 1)); echo $k > "$C"; if [ "$k" -lt "$FAKE_OK_AT" ]; then echo "$FAKE_ERR" >&2; return 1; fi; echo out; }
  AL_GH_BIN=fake; rm -f "$C"; FAKE_OK_AT=3 FAKE_ERR='HTTP 500: x'; s=$(al_gh x 2>/dev/null); ok "$s/$(cat "$C")" "out/3" "500 twice then ok"
  rm -f "$C"; FAKE_OK_AT=9 FAKE_ERR='HTTP 404: x'; al_gh x > /dev/null 2>&1; ok "$?/$(cat "$C")" "1/1" "404 tried once"
  rm -f "$C"; FAKE_OK_AT=9 FAKE_ERR='HTTP 503: x'; al_gh x > /dev/null 2>&1; ok "$?/$(cat "$C")" "1/4" "503 tried 4 times then stops"
  rm -f "$C"; FAKE_OK_AT=2; al_retry_dl t "echo cleaned > $T/clean" fake > /dev/null 2>&1; ok "$?/$(cat "$T/clean")" "0/cleaned" "download retried after clean-up"
  rm -f "$C"; FAKE_OK_AT=9; al_retry_dl t "" fake > /dev/null 2>&1; ok "$?/$(cat "$C")" "1/3" "download 3 tries"
  rm -rf "$T"
  [ "$bad" = 0 ] && echo "ci_retry selftest: PASS $n/$n" || { echo "ci_retry selftest: FAIL"; exit 1; }
fi
