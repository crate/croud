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
    def __init__(self) -> None:
        self._halo: Optional[Halo] = None
        self._depth = 0

    def __enter__(self) -> Halo:
        if self._halo is None:
            self._halo = _create_halo(sys.stderr)
            self._halo.__enter__()
        self._depth += 1
        return self._halo

    def __exit__(self, *exc_info: object) -> None:
        # Callers stop() mid-block, which resets the depth; the exits that
        # follow take it below zero.
        self._depth -= 1
        if self._depth <= 0:
            self.stop()

    def stop(self) -> None:
        self._depth = 0
        if self._halo is not None:
            halo, self._halo = self._halo, None
            halo.stop()


HALO = Spinner()
