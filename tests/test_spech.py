"""Tests of bin/spech and of the package layout. Standard library only.

The real OpenSpec CLI is never called: a stub named `openspec` is put first on PATH and PATH is cut down
to the stub directory plus /usr/bin and /bin. GSD Core is simulated by a VERSION file in a fake config
directory. Everything happens in a temporary directory.

Run:  python3 -B tests/test_spech.py
"""
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.realpath(__file__))
PLUGIN = os.path.dirname(HERE)
SPECH = os.path.join(PLUGIN, "bin", "spech")

STUB = r"""#!/bin/sh
# Stub of the OpenSpec CLI for tests: records its arguments and imitates the store registry.
echo "$*" >> "$SPECH_STUB_LOG"
if [ "$1" = "--version" ]; then echo "${SPECH_STUB_VERSION:-2.1.0}"; exit 0; fi
case "$1 $2" in
  "store register")
    path="$3"; id="$5"
    if [ -n "$SPECH_STUB_REGISTER_FAIL" ]; then echo '{"status":[{"severity":"error"}]}'; exit 1; fi
    mkdir -p "$path/.openspec-store"
    printf 'version: 1\nid: %s\n' "$id" > "$path/.openspec-store/store.yaml"
    printf '%s\t%s\n' "$id" "$path" >> "$SPECH_STUB_REGISTRY"
    printf '{"store":{"id":"%s","root":"%s"},"created_files":[".openspec-store/store.yaml"]}\n' "$id" "$path"
    exit 0;;
  "store list")
    printf '{"stores":['
    sep=""
    if [ -f "$SPECH_STUB_REGISTRY" ]; then
      while IFS="	" read -r id root; do
        printf '%s{"id":"%s","root":"%s"}' "$sep" "$id" "${SPECH_STUB_LIST_ROOT:-$root}"; sep=","
      done < "$SPECH_STUB_REGISTRY"
    fi
    printf '],"status":[]}\n'
    exit 0;;
  "store doctor")
    echo "Issues: none"; exit 0;;
esac
exit 0
"""


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="spech-test-")
        self.tmp = os.path.realpath(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)
        self.root = os.path.join(self.tmp, "product")
        self.spec = os.path.join(self.root, "product-spec")
        self.home = os.path.join(self.tmp, "home")
        self.stub_dir = os.path.join(self.tmp, "stub")
        self.stub_log = os.path.join(self.tmp, "openspec-calls.log")
        for d in (self.root, self.home, self.stub_dir):
            os.makedirs(d)
        stub = os.path.join(self.stub_dir, "openspec")
        with open(stub, "w") as fh:
            fh.write(STUB)
        os.chmod(stub, os.stat(stub).st_mode | stat.S_IXUSR)
        self.claude = os.path.join(self.home, ".claude")
        os.makedirs(os.path.join(self.claude, "gsd-core"))
        with open(os.path.join(self.claude, "gsd-core", "VERSION"), "w") as fh:
            fh.write("1.24.0\n")
        self.env = {
            "PATH": os.pathsep.join([self.stub_dir, "/usr/bin", "/bin"]),
            "HOME": self.home,
            "CLAUDE_CONFIG_DIR": self.claude,
            "SPECH_TODAY": "2026-01-02",
            "SPECH_STUB_LOG": self.stub_log,
            "SPECH_STUB_REGISTRY": os.path.join(self.tmp, "registry.tsv"),
            "GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.com",
            "GIT_COMMITTER_NAME": "Test", "GIT_COMMITTER_EMAIL": "test@example.com",
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
        }

    # helpers
    def spech(self, *args, env=None, root=None):
        full = dict(self.env)
        full.update(env or {})
        proc = subprocess.run([sys.executable, "-B", SPECH, "--root", root or self.root, *args],
                              env=full, capture_output=True, text=True)
        return proc.returncode, proc.stdout, proc.stderr

    def ok(self, *args, **kw):
        rc, out, err = self.spech(*args, **kw)
        self.assertEqual(rc, 0, "spech %s failed: %s%s" % (" ".join(args), out, err))
        return out

    def fails(self, text, *args, **kw):
        rc, out, err = self.spech(*args, **kw)
        self.assertEqual(rc, 2, "spech %s: %s%s" % (" ".join(args), out, err))
        self.assertIn(text, err)

    def git(self, cwd, *args):
        proc = subprocess.run(["git", "-C", cwd, *args], env=self.env, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return proc.stdout.strip()

    def write(self, path, text=""):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as fh:
            fh.write(text)

    def read(self, path):
        with open(path) as fh:
            return fh.read()

    def make_repo(self, path, files=None):
        os.makedirs(path)
        subprocess.run(["git", "init", "-q", "-b", "main", path], env=self.env, check=True)
        for rel, text in (files or {"README.md": "# demo\n"}).items():
            self.write(os.path.join(path, rel), text)
        self.git(path, "add", "-A")
        self.git(path, "commit", "-q", "-m", "initial")
        return path

    def make_spec(self, path=None, answered=True, config="schema: spec-driven\n"):
        """A specification repository as /spech:init leaves it."""
        path = path or self.spec
        os.makedirs(path)
        subprocess.run(["git", "init", "-q", "-b", "main", path], env=self.env, check=True)
        self.write(os.path.join(path, "openspec", "config.yaml"), config)
        for sub in ("openspec/specs", "openspec/changes/archive", "bootstrap", "docs/adr", "docs/system",
                    "user-stories", "uat"):
            os.makedirs(os.path.join(path, sub))
        shutil.copyfile(os.path.join(PLUGIN, "templates", "CLAUDE.md"), os.path.join(path, "CLAUDE.md"))
        if answered:
            root = os.path.dirname(path)
            for kind in ("adr", "system"):
                self.ok("import-docs", "--spec", path, "--kind", kind, "--none", root=root)
        return path

    def check(self, path=None):
        rc, out, _ = self.spech("check-spec", path or self.spec, "--json")
        return rc, json.loads(out)

    def config(self):
        return json.loads(self.read(os.path.join(self.root, ".spech", "config.json")))

    def calls(self):
        if not os.path.exists(self.stub_log):
            return []
        return [line.strip() for line in self.read(self.stub_log).splitlines()
                if line.strip() and line.strip() != "--version"]

    def ready(self):
        """Product directory with an initialized specification repository and a recorded workspace."""
        self.make_spec()
        self.ok("workspace")


class Preflight(Base):
    def test_ready(self):
        rc, out, _ = self.spech("preflight")
        self.assertEqual(rc, 0, out)
        self.assertIn("RESULT: READY", out)
        self.assertRegex(out, r"openspec\s+installed\s+2\.1\.0")
        self.assertIn("1.24.0 (installer-global, found on disk)", out)

    def test_missing_openspec(self):
        rc, out, _ = self.spech("preflight", env={"PATH": "/usr/bin:/bin"})
        self.assertEqual(rc, 1)
        self.assertIn("PROBLEM: OpenSpec CLI is not installed", out)
        self.assertIn("@fission-ai/openspec@2.1.0", out)

    def test_missing_gsd(self):
        os.remove(os.path.join(self.claude, "gsd-core", "VERSION"))
        rc, out, _ = self.spech("preflight")
        self.assertEqual(rc, 1)
        self.assertIn("GSD Core was not found on disk", out)

    def test_other_openspec_version_and_plugin_form(self):
        self.write(os.path.join(self.claude, "plugins", "installed_plugins.json"),
                   json.dumps({"version": 2, "plugins": {"gsd-core@spech": [{"version": "1.24.0"}]}}))
        rc, out, _ = self.spech("preflight", "--json", env={"SPECH_STUB_VERSION": "1.16.0"})
        self.assertEqual(rc, 0)
        report = json.loads(out)
        self.assertEqual(report["openspec"]["status"], "incompatible")
        self.assertEqual({g["form"] for g in report["gsd"]}, {"installer-global", "plugin"})
        self.assertTrue(any("not the target profile" in w for w in report["warnings"]))
        self.assertTrue(any("both by its installer and as a plugin" in w for w in report["warnings"]))
        self.assertEqual(report["problems"], [])


class CheckSpec(Base):
    def test_missing_directory(self):
        rc, report = self.check()
        self.assertEqual(rc, 1)
        self.assertEqual((report["exists"], report["missing"]), (False, ["directory"]))

    def test_fresh_then_answered(self):
        self.make_spec(answered=False)
        rc, report = self.check()
        self.assertEqual(rc, 1)
        self.assertEqual(report["missing"], ["docs:adr", "docs:system"])
        self.assertEqual((report["git"], report["claude_md"]), ("own", "current"))
        self.ok("import-docs", "--kind", "adr", "--none")
        self.ok("import-docs", "--kind", "system", "--later")
        rc, report = self.check()
        self.assertEqual(rc, 0)
        self.assertTrue(report["initialized"])
        self.assertEqual(report["docs"], {"adr": "none", "system": "deferred"})
        self.assertIn("RESULT: INITIALIZED", self.ok("check-spec", "product-spec"))

    def test_writes_nothing(self):
        self.make_spec()
        before = self.git(self.spec, "status", "--porcelain")
        self.spech("check-spec", "product-spec")
        self.spech("check-spec", ".", root=self.spec)
        self.assertEqual(self.git(self.spec, "status", "--porcelain"), before)

    def test_structure_problems(self):
        self.make_spec()
        os.rmdir(os.path.join(self.spec, "docs", "system", "..", "..", "uat"))
        os.remove(os.path.join(self.spec, "openspec", "config.yaml"))
        rc, report = self.check()
        self.assertEqual(rc, 1)
        self.assertIn("openspec:openspec/config.yaml", report["missing"])
        self.assertIn("directory:uat", report["missing"])

    def test_not_its_own_git_repository(self):
        subprocess.run(["git", "init", "-q", "-b", "main", self.root], env=self.env, check=True)
        os.makedirs(self.spec)
        rc, report = self.check()
        self.assertEqual(report["git"], "nested")
        self.assertIn("git", report["missing"])

    def test_claude_md_states(self):
        self.make_spec()
        claude = os.path.join(self.spec, "CLAUDE.md")
        text = self.read(claude)
        self.write(claude, "# Mine\n\n" + text.replace("Product Specification Repository", "Changed"))
        rc, report = self.check()
        self.assertEqual((rc, report["claude_md"]), (0, "differs"))
        self.assertTrue(report["notes"])
        self.write(claude, "# Mine\n")
        rc, report = self.check()
        self.assertEqual((rc, report["claude_md"]), (0, "no-managed-block"))
        os.remove(claude)
        rc, report = self.check()
        self.assertEqual(rc, 1)
        self.assertIn("claude-md", report["missing"])

    def test_language_and_store_id(self):
        self.make_spec(config="schema: spec-driven\ncontext: |\n  Language: Russian\n  All artifacts must be "
                              "written in Russian.\n")
        self.write(os.path.join(self.spec, ".openspec-store", "store.yaml"), "version: 1\nid: demo\n")
        _, report = self.check()
        self.assertEqual((report["language"], report["store_id"]), ("Russian", "demo"))


class Documents(Base):
    def test_import_with_provenance(self):
        self.make_spec(answered=False)
        repo = self.make_repo(os.path.join(self.root, "svc"), {
            "docs/adr/0001-queue.md": "# Use a queue\n", "docs/adr/img/flow.svg": "<svg/>\n",
            "docs/adr/.env": "TOKEN=x\n", "docs/requirements/srs.md": "# SRS\n", "src/main.py": "print(1)\n"})
        found = json.loads(self.ok("find-docs", "svc"))
        self.assertEqual(found["adr"], [{"path": os.path.join("docs", "adr"), "documents": 1}])
        self.assertEqual(found["system"], [{"path": os.path.join("docs", "requirements"), "documents": 1}])
        out = self.ok("import-docs", "--kind", "adr", "svc/docs/adr")
        self.assertIn("Imported 2 file(s) into %s (2 new)" % os.path.join("product-spec", "docs", "adr"), out)
        self.assertIn("SKIPPED .env: looks like a secret or hidden file", out)
        dest = os.path.join(self.spec, "docs", "adr")
        self.assertTrue(os.path.isfile(os.path.join(dest, "img", "flow.svg")))
        self.assertFalse(os.path.exists(os.path.join(dest, ".env")))
        record = self.read(os.path.join(dest, "IMPORTED.md"))
        self.assertIn("- **Status:** imported", record)
        self.assertIn("`svc@%s:docs/adr/0001-queue.md`" % self.git(repo, "rev-parse", "HEAD"), record)
        self.assertNotIn(self.tmp, record)
        self.assertIn("(0 new)", self.ok("import-docs", "--kind", "adr", "svc/docs/adr"))
        self.assertEqual(self.read(os.path.join(dest, "IMPORTED.md")), record)
        self.assertEqual(self.git(repo, "status", "--porcelain"), "")
        self.fails("already holds 2 imported document(s)", "import-docs", "--kind", "adr", "--none")
        self.ok("import-docs", "--kind", "system", "--later")
        self.ok("import-docs", "--kind", "system", "--none")
        self.assertEqual(self.check()[1]["docs"], {"adr": "imported", "system": "none"})

    def test_origin_outside_git_and_uncommitted(self):
        self.make_spec(answered=False)
        loose = os.path.join(self.tmp, "loose")
        self.write(os.path.join(loose, "srs.md"), "# SRS\n")
        repo = self.make_repo(os.path.join(self.root, "svc"), {"arch/overview.md": "one\n"})
        self.write(os.path.join(repo, "arch", "overview.md"), "two\n")
        self.ok("import-docs", "--kind", "system", loose, "svc/arch")
        record = self.read(os.path.join(self.spec, "docs", "system", "IMPORTED.md"))
        self.assertIn("| `srs.md` | `external:srs.md` |", record)
        self.assertRegex(record, r"`svc@[0-9a-f]{40}:arch/overview\.md \(uncommitted\)`")

    def test_conflict_copies_nothing(self):
        self.make_spec(answered=False)
        a = os.path.join(self.tmp, "a")
        self.write(os.path.join(a, "one.md"), "first\n")
        self.write(os.path.join(a, "two.md"), "second\n")
        dest = os.path.join(self.spec, "docs", "system")
        self.write(os.path.join(dest, "two.md"), "different\n")
        rc, _, err = self.spech("import-docs", "--kind", "system", a)
        self.assertEqual(rc, 2)
        self.assertIn("CONFLICT two.md", err)
        self.assertFalse(os.path.exists(os.path.join(dest, "one.md")))
        self.assertEqual(self.check()[1]["docs"]["system"], "unanswered")

    def test_nothing_to_import_and_missing_repository(self):
        self.fails("does not exist; run /spech:init first", "import-docs", "--kind", "adr", "--none")
        self.make_spec(answered=False)
        only_secret = os.path.join(self.tmp, "s")
        self.write(os.path.join(only_secret, ".env"), "TOKEN=x\n")
        self.fails("no document to import", "import-docs", "--kind", "adr", only_secret)
        self.assertEqual(self.check()[1]["docs"]["adr"], "unanswered")

    def test_from_inside_the_specification_repository(self):
        spec = self.make_spec(answered=False)
        self.write(os.path.join(self.tmp, "adr", "0001.md"), "# ADR\n")
        self.ok("import-docs", "--spec", ".", "--kind", "adr", os.path.join(self.tmp, "adr"), root=spec)
        self.ok("import-docs", "--spec", ".", "--kind", "system", "--none", root=spec)
        self.assertIn("RESULT: INITIALIZED", self.ok("check-spec", root=spec))


class Workspace(Base):
    def test_record_is_repeatable_and_fixed(self):
        self.make_spec()
        self.assertEqual(json.loads(self.ok("status", "--json"))["next"], "bootstrap")
        self.ok("workspace", "--language", "ru")
        cfg = self.config()
        self.assertEqual((cfg["spec_dir"], cfg["store_id"], cfg["language"]), ("product-spec", "product-spec", "Russian"))
        self.assertEqual(cfg["store"], {"status": "pending"})
        self.ok("workspace")
        self.assertEqual(self.config()["language"], "Russian")
        self.make_spec(os.path.join(self.root, "other"))
        self.fails("cannot be changed", "workspace", "--spec", "other")

    def test_language_from_the_repository(self):
        self.make_spec(config="schema: spec-driven\ncontext: |\n  Language: German\n")
        self.ok("workspace")
        self.assertEqual(self.config()["language"], "German")

    def test_refusals(self):
        self.fails("is not initialized (directory)", "workspace")
        self.assertEqual(json.loads(self.ok("status", "--json"))["next"], "init")
        self.make_spec(answered=False)
        self.fails("is not initialized (docs:adr, docs:system)", "workspace")
        outside = self.make_spec(os.path.join(self.tmp, "elsewhere", "spec"))
        self.fails("must lie inside the product directory", "workspace", "--spec", outside)
        self.fails("is a specification repository", "workspace", root=outside)
        status = json.loads(self.ok("status", "--json", root=outside))
        self.assertEqual(status["next"], "stop")
        self.assertFalse(os.path.exists(os.path.join(self.root, ".spech")))

    def test_workspace_git(self):
        self.ready()
        self.assertEqual(json.loads(self.ok("status", "--json"))["product_git"], "none")
        self.ok("workspace-git")
        self.assertEqual(json.loads(self.ok("status", "--json"))["product_git"], "own")
        tracked = self.git(self.root, "status", "--porcelain")
        self.assertIn(".spech/", tracked)
        self.assertNotIn("product-spec", tracked)
        self.assertEqual(self.git(self.spec, "rev-parse", "--show-toplevel"), self.spec)


class Store(Base):
    def test_register_and_verify(self):
        self.ready()
        plan = json.loads(self.ok("store", "--dry-run"))
        self.assertEqual(plan["steps"], [["openspec", "store", "register", self.spec, "--id", "product-spec",
                                          "--yes", "--json"]])
        self.assertEqual(self.calls(), [])
        out = self.ok("store")
        self.assertIn("Store product-spec is registered at product-spec", out)
        self.assertEqual(self.calls(), ["store register %s --id product-spec --yes --json" % self.spec,
                                        "store list --json", "store doctor product-spec"])
        self.assertEqual(self.config()["store"]["status"], "ready")
        self.assertEqual(self.check()[1]["store_id"], "product-spec")
        self.assertIn("store register", self.read(os.path.join(self.root, ".spech", "store-setup.log")))
        self.ok("store")

    def test_other_version_needs_force(self):
        self.ready()
        self.fails("is not the target profile", "store", env={"SPECH_STUB_VERSION": "2.2.0"})
        self.assertEqual(self.calls(), [])
        self.ok("store", "--force", env={"SPECH_STUB_VERSION": "2.2.0"})

    def test_failures_are_stops(self):
        self.ready()
        self.fails("store register", "store", env={"SPECH_STUB_REGISTER_FAIL": "1"})
        self.assertEqual(self.config()["store"]["status"], "pending")
        self.assertTrue(os.path.isfile(os.path.join(self.root, ".spech", "store-setup.log")))
        self.fails("reports the root", "store", env={"SPECH_STUB_LIST_ROOT": "/somewhere/else"})
        self.assertEqual(self.config()["store"]["status"], "pending")

    def test_refuses_foreign_identity_and_missing_root(self):
        self.ready()
        self.write(os.path.join(self.spec, ".openspec-store", "store.yaml"), "version: 1\nid: other\n")
        self.fails("already names the store 'other'", "store")
        os.remove(os.path.join(self.spec, "openspec", "config.yaml"))
        self.fails("is not an initialized OpenSpec root", "store", "--dry-run")
        self.assertEqual(self.calls(), [])


class Sources(Base):
    def test_register_inside_outside_and_modes(self):
        self.ready()
        inner = self.make_repo(os.path.join(self.root, "svc-a"))
        outer = self.make_repo(os.path.join(self.tmp, "elsewhere", "svc-b"))
        self.git(outer, "remote", "add", "origin", "https://user:token@example.com/org/svc-b.git")
        a = json.loads(self.ok("add-source", "svc-a"))
        self.assertEqual((a["mode"], a["map_path"], a["registered"], a["dirty"]), ("new-project", "svc-a", "new", False))
        b = json.loads(self.ok("add-source", outer))
        self.assertEqual(b["map_path"], os.path.join("sources", "svc-b"))
        self.assertEqual(os.path.realpath(os.path.join(self.root, "sources", "svc-b")), outer)
        by_name = {s["name"]: s for s in self.config()["sources"]}
        self.assertEqual(by_name["svc-b"]["remote"], "https://example.com/org/svc-b.git")
        self.assertEqual(by_name["svc-a"]["head"], self.git(inner, "rev-parse", "HEAD"))
        again = json.loads(self.ok("add-source", "svc-a"))
        self.assertEqual(again["registered"], "already")
        self.write(os.path.join(self.root, ".planning", "PROJECT.md"))
        c = json.loads(self.ok("add-source", self.make_repo(os.path.join(self.root, "svc-c"))))
        self.assertEqual(c["mode"], "new-milestone")

    def test_register_refusals(self):
        self.fails("is not a bootstrap workspace", "add-source", "anything")
        self.ready()
        plain = os.path.join(self.root, "plain")
        os.makedirs(plain)
        repo = self.make_repo(os.path.join(self.root, "svc"), {"sub/x.txt": "x\n"})
        for path, text in ((plain, "not a Git repository"), (os.path.join(repo, "sub"), "give the repository root"),
                           (self.spec, "overlaps the specification repository"),
                           (os.path.join(self.root, "missing"), "is not a directory")):
            self.fails(text, "add-source", path)
        self.ok("add-source", repo)
        other = self.make_repo(os.path.join(self.tmp, "other", "svc"))
        self.fails("already used", "add-source", other)
        self.ok("add-source", other, "--name", "svc-2")

    def test_product_directory_inside_source_is_refused(self):
        repo = self.make_repo(os.path.join(self.tmp, "application"))
        root = os.path.join(repo, "work")
        self.make_spec(os.path.join(root, "product-spec"))
        self.ok("workspace", root=root)
        self.fails("sources are read-only", "add-source", repo, root=root)

    def test_verify_sources_and_no_writes(self):
        self.ready()
        repo = self.make_repo(os.path.join(self.root, "svc"), {"a.txt": "one\n", "docs/adr/0001-x.md": "# ADR\n"})
        head = self.git(repo, "rev-parse", "HEAD")
        self.ok("add-source", "svc")
        self.ok("find-docs", "svc")
        self.ok("import-docs", "--kind", "system", "svc/docs/adr")
        self.ok("render", "rules")
        self.ok("render", "mission")
        self.ok("store")
        self.assertIn("RESULT: MATCH", self.ok("verify-sources"))
        self.assertEqual(self.git(repo, "status", "--porcelain"), "")
        self.assertEqual(self.git(repo, "rev-parse", "HEAD"), head)
        self.write(os.path.join(repo, "a.txt"), "two\n")
        rc, out, _ = self.spech("verify-sources")
        self.assertEqual(rc, 1)
        self.assertIn("MISMATCH svc: working tree state changed", out)
        self.git(repo, "commit", "-q", "-am", "change")
        rc, out, _ = self.spech("verify-sources")
        self.assertEqual(rc, 1)
        self.assertIn("HEAD", out)
        self.assertIn("UPDATED", self.ok("verify-sources", "--update"))
        self.assertIn("RESULT: MATCH", self.ok("verify-sources"))


class Pipeline(Base):
    def pipeline(self):
        return json.loads(self.read(os.path.join(PLUGIN, "templates", "bootstrap", "pipeline.json")))

    def test_pipeline_is_consistent(self):
        p = self.pipeline()
        self.assertEqual([ph["n"] for ph in p["phases"]], list(range(1, 9)))
        stages = {s["id"] for s in p["stages"]}
        self.assertEqual([ph["stage"] for ph in p["phases"]], list("AAABBCCC"))
        self.assertTrue(all(ph["stage"] in stages for ph in p["phases"]))
        ids = [r["id"] for ph in p["phases"] for r in ph["requirements"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(ids), 47)
        for ph in p["phases"]:
            prefix = ph["requirements"][0]["id"].split("-")[0]
            self.assertEqual([r["id"] for r in ph["requirements"]],
                             ["%s-%02d" % (prefix, i + 1) for i in range(len(ph["requirements"]))])
        gates = {g["id"]: g["phase"] for g in p["gates"]}
        self.assertEqual(gates, {ph["gate"]: ph["n"] for ph in p["phases"] if ph["gate"]})
        stage_b = [ph for ph in p["phases"] if ph["stage"] == "B"][0]
        self.assertIn("spech store", stage_b["requirements"][0]["text"])

    def test_render(self):
        self.ready()
        self.fails("register a source repository first", "render", "mission")
        self.make_repo(os.path.join(self.root, "svc-a"))
        self.make_repo(os.path.join(self.root, "svc-b"))
        self.ok("add-source", "svc-a")
        self.ok("workspace", "--language", "ru")
        self.ok("render", "mission")
        mission = self.read(os.path.join(self.root, ".spech", "MISSION.md"))
        self.assertNotIn("{{", mission)
        self.assertNotIn("{language}", mission)
        self.assertIn("**Russian**", mission)
        self.assertIn("| `svc-a` | `svc-a` | `main` |", mission)
        self.assertIn("exactly the 47 requirement IDs", mission)
        self.assertIn("- `docs/adr/`: the owner said there are none", mission)
        for phase in self.pipeline()["phases"]:
            self.assertIn("### Phase %d: %s" % (phase["n"], phase["title"]), mission)
            for req in phase["requirements"]:
                self.assertIn("**%s**:" % req["id"], mission)
        self.assertIn("Rules import in CLAUDE.md: created", self.ok("render", "rules"))
        self.assertIn("Rules import in CLAUDE.md: unchanged", self.ok("render", "rules"))
        self.assertEqual(self.read(os.path.join(self.root, "CLAUDE.md")).count("@.spech/RULES.md"), 1)
        rules = self.read(os.path.join(self.root, ".spech", "RULES.md"))
        self.assertNotIn("{{", rules)
        self.assertIn("Source repositories: `svc-a`.", rules)
        self.fails("no GSD project yet", "render", "milestone", "--source", "svc-a")
        self.write(os.path.join(self.root, ".planning", "PROJECT.md"))
        self.ok("add-source", "svc-b")
        self.ok("render", "milestone", "--source", "svc-b")
        context = self.read(os.path.join(self.root, ".planning", "MILESTONE-CONTEXT.md"))
        self.assertNotIn("{{", context)
        new, old = context.split("## Repositories already in the baseline")
        self.assertIn("`svc-b`", new)
        self.assertIn("`svc-a`", old.split("## Existing documents")[0])

    def test_rules_import_into_nested_claude_md(self):
        self.ready()
        self.make_repo(os.path.join(self.root, "svc"))
        self.ok("add-source", "svc")
        self.write(os.path.join(self.root, ".claude", "CLAUDE.md"), "# Mine\n")
        self.assertIn(os.path.join(".claude", "CLAUDE.md") + ": updated", self.ok("render", "rules"))
        text = self.read(os.path.join(self.root, ".claude", "CLAUDE.md"))
        self.assertTrue(text.startswith("# Mine\n"))
        self.assertIn("@../.spech/RULES.md", text)
        self.assertFalse(os.path.exists(os.path.join(self.root, "CLAUDE.md")))

    def roadmap(self, titles, first=1):
        lines = ["# Roadmap", "", "## Phases", ""]
        lines += ["- [ ] **Phase %d: %s** - summary" % (first + i, t) for i, t in enumerate(titles)]
        lines += ["", "## Phase Details", ""]
        for i, title in enumerate(titles):
            lines += ["### Phase %d: %s" % (first + i, title), "**Goal**: x", ""]
        return "\n".join(lines)

    def test_verify_roadmap(self):
        p = self.pipeline()
        titles = [ph["title"] for ph in p["phases"]]
        ids = [r["id"] for ph in p["phases"] for r in ph["requirements"]]
        planning = os.path.join(self.root, ".planning")

        def write(roadmap, reqs):
            self.write(os.path.join(planning, "ROADMAP.md"), roadmap)
            self.write(os.path.join(planning, "REQUIREMENTS.md"),
                       "\n".join("- [ ] **%s**: text" % i for i in reqs) + "\n")

        self.fails("ROADMAP.md does not exist yet", "verify-roadmap")
        write(self.roadmap(titles), ids)
        self.assertIn("RESULT: CONFORMS", self.ok("verify-roadmap"))
        write(self.roadmap([t.replace("&", "and") for t in titles]), ids)
        self.assertIn("RESULT: CONFORMS", self.ok("verify-roadmap"))
        renamed = list(titles)
        renamed[2] = "Code Archaeology"
        write(self.roadmap(renamed), ids[:-1] + ["TRACE-055"])
        rc, out, _ = self.spech("verify-roadmap")
        self.assertEqual(rc, 1)
        self.assertIn("DEVIATION: phase 3 is 'Code Archaeology'", out)
        self.assertIn("DEVIATION: requirement TRACE-05 is missing", out)
        write(self.roadmap(titles + ["Extra"]), ids)
        rc, out, _ = self.spech("verify-roadmap")
        self.assertEqual(rc, 1)
        self.assertIn("expected 8 phases, the roadmap has 9", out)
        both = self.roadmap(titles) + "\n" + self.roadmap([t + " (svc-b)" for t in titles], first=9)
        write(both, [])
        self.assertIn("RESULT: CONFORMS", self.ok("verify-roadmap", "--mode", "milestone"))
        rc, _, _ = self.spech("verify-roadmap")
        self.assertEqual(rc, 1)


class Package(unittest.TestCase):
    """The files of the plugin agree with each other."""

    def read(self, *parts):
        with open(os.path.join(PLUGIN, *parts), encoding="utf-8") as fh:
            return fh.read()

    def test_manifests(self):
        plugin = json.loads(self.read(".claude-plugin", "plugin.json"))
        market = json.loads(self.read(".claude-plugin", "marketplace.json"))
        self.assertEqual(plugin["name"], "spech")
        self.assertIn("gsd-core", plugin["dependencies"])
        out = subprocess.run([sys.executable, "-B", SPECH, "--version"], capture_output=True, text=True).stdout
        self.assertEqual(out.strip(), "spech " + plugin["version"])
        entries = {p["name"]: p for p in market["plugins"]}
        self.assertEqual(set(entries), {"spech", "gsd-core"})
        self.assertEqual(entries["spech"]["source"], "./")
        gsd = entries["gsd-core"]["source"]
        self.assertEqual((gsd["source"], gsd["repo"]), ("github", "open-gsd/gsd-core"))
        self.assertRegex(gsd["sha"], r"^[0-9a-f]{40}$")

    def test_skills(self):
        names = sorted(os.listdir(os.path.join(PLUGIN, "skills")))
        self.assertEqual(names, ["bootstrap", "derive", "init"])
        for name in names:
            text = self.read("skills", name, "SKILL.md")
            front = re.match(r"^---\n(.*?)\n---\n", text, re.S)
            self.assertIsNotNone(front, name)
            self.assertIn("name: %s\n" % name, front.group(1) + "\n")
            self.assertIn("description:", front.group(1))
            self.assertIn("disable-model-invocation: true", front.group(1))

    def test_skills_use_existing_helper_commands_and_files(self):
        help_text = subprocess.run([sys.executable, "-B", SPECH, "--help"], capture_output=True, text=True).stdout
        commands = set(re.search(r"\{([a-z,-]+)\}", help_text).group(1).split(","))
        for name in ("init", "bootstrap"):
            text = self.read("skills", name, "SKILL.md")
            used = set(re.findall(r"`spech ([a-z][a-z-]+)", text))
            self.assertTrue(used, name)
            self.assertEqual(used - commands, set(), name)
            for rel in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([A-Za-z0-9_./-]+)", text):
                self.assertTrue(os.path.exists(os.path.join(PLUGIN, rel)), "%s: %s" % (name, rel))

    def test_templates(self):
        claude = self.read("templates", "CLAUDE.md")
        self.assertEqual((claude.count("<!-- SPECH:BEGIN -->"), claude.count("<!-- SPECH:END -->")), (1, 1))
        for name in ("MISSION.md", "MILESTONE-CONTEXT.md", "RULES.md", "pipeline.json"):
            self.assertTrue(os.path.isfile(os.path.join(PLUGIN, "templates", "bootstrap", name)), name)
        for name in ("prd.md", "tasks.md", "uat.md", "user-story.md"):
            self.assertTrue(os.path.isfile(os.path.join(PLUGIN, "templates", name)), name)


if __name__ == "__main__":
    unittest.main(verbosity=1)
