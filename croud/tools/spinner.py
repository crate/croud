import io
import sys
from typing import Optional, TextIO

from halo import Halo

# It's sadly not possible to set arbitrary colours, but cyan (the default)
# is close(ish) to Crate Blue (#00a6d1).


def _create_halo(stream: Optional[TextIO]) -> Halo:
    # stderr is None when file descriptor 2 is closed (e.g. pythonw). Halo
    # still touches the stream on stop(), so fall back to a sink instead.
    if stream is None:
        stream = io.StringIO()
    # The spinner is an interactive element: only animate it on a terminal,
    # otherwise its frames end up in piped output (CI logs, notebooks).
    return Halo(
        text="Working ...",
        spinner="dots",
        stream=stream,
        enabled=stream.isatty(),
    )


class Spinner:
    """Resolve the Halo spinner at use time, against the current stderr."""

    def __init__(self) -> None:
        self._halo: Optional[Halo] = None

    def __enter__(self) -> Halo:
        halo = _create_halo(sys.stderr)
        self._halo = halo
        return halo.__enter__()

    def __exit__(self, *exc_info: object) -> None:
        self.stop()

    def stop(self) -> None:
        if self._halo is not None:
            halo, self._halo = self._halo, None
            halo.stop()


HALO = Spinner()
