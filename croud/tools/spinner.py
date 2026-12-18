import sys
from typing import TextIO

from halo import Halo

# It's sadly not possible to set arbitrary colours, but cyan (the default)
# is close(ish) to Crate Blue (#00a6d1).


def _create_halo(stream: TextIO) -> Halo:
    # The spinner is an interactive element: only animate it on a terminal,
    # otherwise its frames end up in piped output (CI logs, notebooks).
    return Halo(
        text="Working ...",
        spinner="dots",
        stream=stream,
        enabled=stream.isatty(),
    )


HALO = _create_halo(sys.stderr)
