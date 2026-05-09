"""
UC7 Mobile Accelerometer Service — SPCS container v3.
Receives accelerometer data from mobile phones via public REST endpoint,
buffers events in memory, and exposes them via a service function endpoint
for SQL-based ingestion (no direct Snowflake connection needed).
"""
import os, math, logging, json, time, threading
from collections import deque
from flask import Flask, request, jsonify

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
log = logging.getLogger("uc7-accel")

# ── In-memory event buffer (thread-safe) ─────────────────────────────
_buffer_lock = threading.Lock()
_event_buffer = deque(maxlen=50000)  # cap at 50k events

# ── Wind-speed mapping (magnitude → wind m/s) ───────────────────────
BASE_WIND = 5.0
MAG_THRESHOLD = 10.5
MAX_EXTRA_WIND = 10.0
MAG_SCALE = 30.0

def map_wind(magnitude):
    excess = max(0.0, magnitude - MAG_THRESHOLD)
    extra = min(MAX_EXTRA_WIND, (excess / MAG_SCALE) * MAX_EXTRA_WIND)
    return round(BASE_WIND + extra, 2)


# ── Public REST endpoints (called by mobile phones) ──────────────────

@app.route("/health", methods=["GET"])
def health():
    with _buffer_lock:
        buf_size = len(_event_buffer)
    return jsonify({
        "status": "ok",
        "version": "v3",
        "method": "buffer_and_flush",
        "buffer_size": buf_size,
    }), 200


@app.route("/api/accel", methods=["POST"])
def ingest_accel():
    """Accept accelerometer readings from phones, buffer in memory."""
    try:
        body = request.get_json(force=True)
    except Exception:
        return jsonify({"error": "invalid JSON"}), 400

    events = body if isinstance(body, list) else [body]
    if not events:
        return jsonify({"error": "empty payload"}), 400

    session_id = events[0].get("session_id", "unknown")
    ts = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
    buffered = 0

    with _buffer_lock:
        for ev in events:
            ax = float(ev.get("x", ev.get("accel_x", 0)))
            ay = float(ev.get("y", ev.get("accel_y", 0)))
            az = float(ev.get("z", ev.get("accel_z", 0)))
            mag = math.sqrt(ax*ax + ay*ay + az*az)
            wind = map_wind(mag)
            sid = ev.get("session_id", session_id)
            _event_buffer.append({
                "ts": ts,
                "session_id": sid,
                "accel_x": round(ax, 4),
                "accel_y": round(ay, 4),
                "accel_z": round(az, 4),
                "magnitude": round(mag, 4),
                "mapped_wind_speed_ms": wind,
            })
            buffered += 1

    log.info(f"Buffered {buffered} events for session {session_id}, total buffer: {len(_event_buffer)}")
    return jsonify({
        "status": "ok",
        "buffered": buffered,
        "session_id": session_id,
    }), 200


@app.route("/api/flush", methods=["POST"])
def flush_buffer():
    """
    Service function endpoint: return all buffered events as JSON and clear the buffer.
    Called via SQL: SELECT UC7_MOBILE.APP.FLUSH_ACCEL_BUFFER();
    Service functions send POST with JSON body: {"data": [[0, row_num], ...]}
    """
    with _buffer_lock:
        events = list(_event_buffer)
        _event_buffer.clear()

    log.info(f"Flushed {len(events)} events")

    # Service functions expect response format: {"data": [[0, result], ...]}
    return jsonify({"data": [[0, json.dumps(events)]]}), 200


@app.route("/api/peek", methods=["GET"])
def peek_buffer():
    """Return buffer contents without clearing (for debugging)."""
    with _buffer_lock:
        events = list(_event_buffer)
    return jsonify({
        "count": len(events),
        "events": events[-20:],  # last 20
    }), 200


@app.route("/api/status", methods=["GET"])
def status():
    with _buffer_lock:
        buf_size = len(_event_buffer)
    return jsonify({
        "status": "running",
        "buffer_size": buf_size,
    }), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
