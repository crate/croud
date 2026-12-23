# Licensed to CRATE Technology GmbH ("Crate") under one or more contributor
# license agreements.  See the NOTICE file distributed with this work for
# additional information regarding copyright ownership.  Crate licenses
# this file to you under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.  You may
# obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.  See the
# License for the specific language governing permissions and limitations
# under the License.
#
# However, if you have executed another commercial license agreement
# with Crate these terms will supersede the license and you may use the
# software solely pursuant to the terms of the relevant commercial agreement.

# type: ignore

import io
import sys

from croud.tools.spinner import HALO, _create_halo


class TtyStream(io.StringIO):
    def isatty(self) -> bool:
        return True


def test_spinner_disabled_for_non_tty_stream():
    assert _create_halo(io.StringIO()).enabled is False


def test_spinner_enabled_for_tty_stream():
    assert _create_halo(TtyStream()).enabled is True


def test_spinner_accepts_missing_stream():
    halo = _create_halo(None)
    assert halo.enabled is False
    halo.stop()


def test_spinner_resolves_tty_state_at_start(monkeypatch):
    monkeypatch.setattr(sys, "stderr", io.StringIO())
    with HALO as halo:
        assert halo.enabled is False

    monkeypatch.setattr(sys, "stderr", TtyStream())
    with HALO as halo:
        assert halo.enabled is True


def test_spinner_stop_without_start_is_noop():
    HALO.stop()


def test_spinner_nested_blocks_run_until_outermost_exit(monkeypatch):
    monkeypatch.setattr(sys, "stderr", TtyStream())
    with HALO as outer:
        with HALO as inner:
            assert inner is outer
        assert HALO._halo is outer
        assert outer.spinner_id is not None
    assert HALO._halo is None
    assert outer.spinner_id is None


def test_spinner_exit_after_explicit_stop_does_not_underflow(monkeypatch):
    monkeypatch.setattr(sys, "stderr", TtyStream())
    with HALO:
        with HALO:
            HALO.stop()
    assert HALO._depth == 0
    with HALO as halo:
        assert HALO._depth == 1
    assert halo.spinner_id is None
