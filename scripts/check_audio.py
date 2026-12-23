"""Did the agent actually speak? Measures the agent's channel in a call recording.

The failure this exists for is silent: Bolna logs a synthesizer request, logs no error,
and emits no audio. Nothing in the API says so. The only honest check is the recording.

    python -I scripts/check_audio.py            # newest web call
    python -I scripts/check_audio.py <exec_id>
"""
import sys, pathlib, urllib.request, urllib.error
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bolna, fetch_calls

SCRATCH = pathlib.Path(__file__).resolve().parents[1] / "data"
SCRATCH.mkdir(exist_ok=True)


def download(exec_id):
    """Follow api.bolna.ai's redirect to S3 WITHOUT the auth header: S3 rejects two
    auth mechanisms at once and answers 400 InvalidArgument."""
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            raise urllib.error.HTTPError(req.full_url, code, newurl, headers, fp)
    url = f"https://api.bolna.ai/recordings/call/{exec_id}"
    hdr = {"Authorization": f"Bearer {bolna.env()['BOLNA_API_KEY']}"}
    try:
        urllib.request.build_opener(NoRedirect).open(
            urllib.request.Request(url, headers=hdr), timeout=45)
    except urllib.error.HTTPError as e:
        if e.code not in (301, 302, 303, 307, 308):
            raise SystemExit(f"recording unavailable: HTTP {e.code}")
        with urllib.request.urlopen(e.msg, timeout=120) as r:
            data = r.read()
    out = SCRATCH / f"{exec_id[:8]}.flac"
    out.write_bytes(data)
    return out


def report(path):
    import soundfile as sf, numpy as np
    d, sr = sf.read(str(path))
    if d.ndim == 1:
        raise SystemExit("mono recording: the two legs cannot be separated")
    print(f"{len(d)/sr:.1f}s, {d.shape[1]} channels\n")
    spoke = {}
    for ch in range(d.shape[1]):
        x = d[:, ch]
        secs = [i for i in range(int(len(x)/sr))
                if np.sqrt(np.mean(x[i*sr:(i+1)*sr]**2)) > 0.01]
        spoke[ch] = secs
        who = "agent" if ch == 1 else "caller"
        span = f"{secs[0]}s-{secs[-1]}s" if secs else "silent"
        print(f"  channel {ch} ({who}): {len(secs)}s of speech, {span}")
    agent = spoke.get(1, [])
    print()
    if not agent:
        print("FAIL: the agent never spoke.")
    elif agent[-1] <= 12:
        print(f"FAIL: the agent spoke only up to {agent[-1]}s - the welcome message and "
              "nothing after. This is the silent-TTS fault; see docs/test-log.md.")
    else:
        print(f"PASS: the agent is still speaking at {agent[-1]}s, so synthesis ran "
              "past the welcome message.")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        eid = sys.argv[1]
    else:
        web = [c for c in fetch_calls.list_calls(6)
               if (c.get("telephony_data") or {}).get("provider") == "web-call"]
        if not web:
            raise SystemExit("no web calls in the last 6 hours")
        eid = web[0].get("id") or web[0].get("execution_id")
    print(f"execution {eid}")
    report(download(eid))
