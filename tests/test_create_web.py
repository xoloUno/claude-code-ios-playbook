#!/usr/bin/env python3
"""Tests for create-web.sh: the generated <app>-web repo, and that only --publish runs gh."""
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest

PLAYBOOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GIT = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com",
       "GIT_CONFIG_GLOBAL": os.devnull}
APP = {"APP_NAME": "Salt & Pepper", "BUNDLE_ID": "com.example.demo", "TEAM_ID": "ABCDE12345",
       "ORG": "ExampleOrg", "DEVELOPER_NAME": "Pat Example", "DEVELOPER_EMAIL": "private@example.com",
       "CONTACT_EMAIL": "help@example.com",
       "WEB_DOMAIN": "", "WORKERS_SUBDOMAIN": "example"}


class CreateWebTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="create-web-test-")
        self.playbook = os.path.join(self.tmp, "playbook")
        os.makedirs(os.path.join(self.playbook, "packs", "ios"))
        shutil.copy(os.path.join(PLAYBOOK, "create-web.sh"), self.playbook)
        shutil.copytree(os.path.join(PLAYBOOK, "packs", "ios", "web-template"),
                        os.path.join(self.playbook, "packs", "ios", "web-template"))
        self.web = os.path.join(self.tmp, "demo-web")
        # A stand-in gh that records each call.
        self.gh_log = os.path.join(self.tmp, "gh.log")
        bin_dir = os.path.join(self.tmp, "bin")
        os.makedirs(bin_dir)
        gh = os.path.join(bin_dir, "gh")
        with open(gh, "w") as f:
            f.write('#!/bin/sh\necho "$@" >> "$GH_LOG"\n')
        os.chmod(gh, 0o755)
        self.env = dict(os.environ, **GIT, **APP, GH_LOG=self.gh_log,
                        PATH=bin_dir + os.pathsep + os.environ["PATH"])

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def run_script(self, *args, **env):
        return subprocess.run(["bash", os.path.join(self.playbook, "create-web.sh"), *args],
                              capture_output=True, text=True, env=dict(self.env, **env))

    def read(self, *parts):
        with open(os.path.join(self.web, *parts), encoding="utf-8") as f:
            return f.read()

    def git(self, *args):
        return subprocess.run(["git", "-C", self.web, *args], capture_output=True, text=True,
                              env=self.env, check=True).stdout

    def test_creates_a_filled_in_committed_repo_without_calling_gh(self):
        r = self.run_script("demo-app")
        self.assertEqual(r.returncode, 0, r.stderr)
        files = set(self.git("ls-files").split())
        self.assertEqual(files, {
            ".gitignore", "AGENTS.md", "CLAUDE.md", "README.md", "wrangler.jsonc",
            "public/index.html", "public/privacy.html", "public/terms.html", "public/404.html",
            "public/style.css", "public/_headers", "public/.well-known/apple-app-site-association"})
        self.assertEqual(os.readlink(os.path.join(self.web, "CLAUDE.md")), "AGENTS.md")
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual(self.git("branch", "--show-current").strip(), "main")
        for name in files:
            self.assertIsNone(re.search(r"__[A-Z_]+__", self.read(name)), name)
            self.assertNotIn("private@example.com", self.read(name), name)
        self.assertIn("<title>Salt &amp; Pepper</title>", self.read("public", "index.html"))
        self.assertIn('href="mailto:help@example.com"', self.read("public", "index.html"))
        agents = self.read("AGENTS.md")
        self.assertIn("ABCDE12345.com.example.demo", agents)
        self.assertIn("https://demo-web.example.workers.dev", agents)
        self.assertIn("../demo-app", agents)
        self.assertFalse(os.path.exists(self.gh_log), "creating must not call gh")

    def test_universal_links_file_and_settings_are_valid_json(self):
        self.assertEqual(self.run_script("Demo-app").returncode, 0)
        self.web = os.path.join(self.tmp, "Demo-web")
        self.assertEqual(json.loads(self.read("public", ".well-known", "apple-app-site-association")),
                         {"applinks": {"details": []}})
        config = json.loads(re.sub(r"^\s*//.*$", "", self.read("wrangler.jsonc"), flags=re.M))
        self.assertEqual(config["name"], "demo-web")
        self.assertEqual(config["assets"], {"directory": "./public", "not_found_handling": "404-page"})

    def test_url_prefers_the_domain(self):
        for env, want in (({"WEB_DOMAIN": "demo.example"}, "https://demo.example"),
                          ({}, "https://demo-web.example.workers.dev"),
                          ({"WORKERS_SUBDOMAIN": ""}, "https://demo-web.YOUR_SUBDOMAIN.workers.dev")):
            self.assertEqual(self.run_script("--url", "demo-app", **env).stdout.strip(), want)
        self.assertFalse(os.path.exists(self.web))

    def test_refuses_to_overwrite(self):
        os.makedirs(self.web)
        r = self.run_script("demo-app")
        self.assertEqual(r.returncode, 1)
        self.assertIn("already exists", r.stderr)
        self.assertEqual(os.listdir(self.web), [])

    def test_publish_creates_a_public_repo_from_a_clean_folder(self):
        self.assertEqual(self.run_script("demo-app").returncode, 0)
        r = self.run_script("--publish", "demo-app")
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(self.gh_log) as f:
            calls = f.read().splitlines()
        self.assertEqual(len(calls), 1)
        self.assertTrue(calls[0].startswith("repo create ExampleOrg/demo-web --public --source "), calls[0])

    def test_publish_refuses_unready_folders(self):
        self.assertEqual(self.run_script("--publish", "demo-app").returncode, 1)  # no folder
        self.assertEqual(self.run_script("demo-app").returncode, 0)
        with open(os.path.join(self.web, "README.md"), "a") as f:
            f.write("draft\n")
        self.assertIn("uncommitted", self.run_script("--publish", "demo-app").stderr)
        self.git("checkout", "README.md")
        self.git("remote", "add", "origin", "https://example.com/x.git")
        self.assertIn("origin", self.run_script("--publish", "demo-app").stderr)
        self.assertFalse(os.path.exists(self.gh_log))

    def test_bootstrap_creates_the_web_repo_and_links_to_it(self):
        with open(os.path.join(PLAYBOOK, "bootstrap.sh"), encoding="utf-8") as f:
            text = f.read()
        web = text[text.index("# --- Website repo"):text.index("# --- Fastlane metadata directory")]
        urls = [l for l in text.splitlines() if re.search(r"(privacy|support|marketing)_url\.txt$", l)]
        self.assertEqual(len(urls), 3)
        app = os.path.join(self.tmp, "demo-app")
        os.makedirs(os.path.join(app, "fastlane", "metadata", "en-US"))
        harness = "\n".join(["set -euo pipefail", f'SCRIPT_DIR="{self.playbook}"; REPO_NAME=demo-app', web, *urls])
        r = subprocess.run(["bash", "-c", harness], cwd=app, capture_output=True, text=True, env=self.env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.isfile(os.path.join(self.web, "public", "privacy.html")))
        base = "https://demo-web.example.workers.dev/"
        for name, want in (("privacy", base + "privacy.html"), ("support", base), ("marketing", base)):
            with open(os.path.join(app, "fastlane", "metadata", "en-US", f"{name}_url.txt")) as f:
                self.assertEqual(f.read().strip(), want)
        self.assertFalse(os.path.exists(self.gh_log))


if __name__ == "__main__":
    unittest.main()
