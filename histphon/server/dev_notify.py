import os
import threading
import urllib.request

READY_CALLBACK_ENV = "HISTPHON_READY_CALLBACK"


def notify_ready() -> None:
    """Signal the supervisor that this worker has (re)started and is serving.

    When the supervisor sets ``HISTPHON_READY_CALLBACK`` to a per-version URL,
    POST to it on startup so the gateway can emit a Server-Sent ``reloaded``
    event. Runs fire-and-forget on a daemon thread; an unset env var (e.g. the
    app run standalone) or any failure is a silent no-op, so it never disrupts
    startup.
    """
    callback = os.environ.get(READY_CALLBACK_ENV)
    if not callback:
        return

    def _post() -> None:
        try:
            request = urllib.request.Request(callback, data=b"", method="POST")
            urllib.request.urlopen(request, timeout=2)
        except Exception:
            pass  # best-effort signal; never let it surface

    threading.Thread(target=_post, daemon=True).start()
