# Copyright OpenSearch Contributors
# SPDX-License-Identifier: Apache-2.0
#
# The OpenSearch Contributors require contributions made to
# this file be licensed under the Apache-2.0 license or a
# compatible open source license.

import os
import stat
import subprocess
import tempfile
import unittest
from typing import Dict, List

ENTRYPOINTS = [
    "opensearch-docker-entrypoint-1.x.sh",
    "opensearch-docker-entrypoint-2.x.sh",
    "opensearch-docker-entrypoint-3.x.sh",
    "opensearch-docker-entrypoint-default.x.sh",
]


@unittest.skipIf(os.name == "nt", "the entrypoint scripts need bash")
class TestOpenSearchDockerEntrypoint(unittest.TestCase):
    def run_entrypoint(self, script: str, env: Dict[str, str]) -> List[str]:
        path = os.path.join(os.path.dirname(__file__), "..", "..", "docker", "release", "config", "opensearch", script)
        with tempfile.TemporaryDirectory() as tmp:
            # id returns uid 1000 so the root check passes even when CI runs as root.
            id_stub = os.path.join(tmp, "id")
            with open(id_stub, "w") as f:
                f.write("#!/bin/bash\necho 1000\n")
            # opensearch prints each argument on its own line so the -E options can be inspected.
            opensearch_stub = os.path.join(tmp, "opensearch")
            with open(opensearch_stub, "w") as f:
                f.write('#!/bin/bash\nfor a in "$@"; do echo "ARG:$a"; done\n')
            for stub in (id_stub, opensearch_stub):
                os.chmod(stub, os.stat(stub).st_mode | stat.S_IXUSR)
            result = subprocess.run(
                ["/bin/bash", path],
                env={"PATH": tmp + ":" + os.environ["PATH"], **env},
                capture_output=True,
                text=True,
                check=True,
            )
        return [line[len("ARG:"):] for line in result.stdout.splitlines() if line.startswith("ARG:")]

    def test_multiline_value_is_not_parsed_as_settings(self) -> None:
        for script in ENTRYPOINTS:
            with self.subTest(script=script):
                args = self.run_entrypoint(
                    script,
                    {"cluster.name": "testcluster", "CI_MERGE_REQUEST_DESCRIPTION": "hello\ndemo.setting=plop\nprocessors=4"},
                )
                self.assertEqual(args, ["-Ecluster.name=testcluster"])

    def test_settings_with_equals_in_value_are_kept(self) -> None:
        for script in ENTRYPOINTS:
            with self.subTest(script=script):
                args = self.run_entrypoint(script, {"cluster.name": "testcluster", "path.repo": "a=b", "processors": "2"})
                self.assertEqual(sorted(args), ["-Ecluster.name=testcluster", "-Epath.repo=a=b", "-Eprocessors=2"])

    def test_empty_value_is_skipped(self) -> None:
        for script in ENTRYPOINTS:
            with self.subTest(script=script):
                args = self.run_entrypoint(script, {"cluster.name": ""})
                self.assertEqual(args, [])
