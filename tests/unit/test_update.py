"""The updater (update.py): which release is newer, the answer to the question,
and putting the files in place. GitHub and the keys are made up; the files are
real, in a folder of their own."""

import functools
import hashlib
import http.server
import os
import sys
import tempfile
import threading
import types
import unittest
import zipfile
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src"))
import paths  # noqa: E402
import update  # noqa: E402
from strings import FILES, STRINGS  # noqa: E402


def release(tag, name=update.ZIP, digest="sha256:abc"):
    return {"tag_name": tag, "assets": [{"name": name, "digest": digest, "browser_download_url": "there"}]}


def write(folder, **files):
    """Files by name, with __ for a folder and _ for a dot: data__a_txt is data/a.txt."""
    for name, text in files.items():
        file = os.path.join(folder, *name.replace("__", "/").replace("_", ".").split("/"))
        os.makedirs(os.path.dirname(file), exist_ok=True)
        with open(file, "w") as f:
            f.write(text)


def contents(folder):
    """Every file as text; Latin-1 takes any byte, and a downloaded zip can be among them."""
    out = {}
    for name in update.files(folder):
        with open(os.path.join(folder, name), encoding="latin-1") as f:
            out[name.replace(os.sep, "/")] = f.read()
    return out


class Newer(unittest.TestCase):
    def test_only_a_higher_number(self):
        for tag, version, new in (("v1.0.1", "1.0.0", "1.0.1"), ("v1.10.0", "1.9.0", "1.10.0"), ("v2.0.0", "1.9.9", "2.0.0"),
                                  ("v1.0.0", "1.0.0", None), ("v1.0.0", "1.0.1", None)):
            found = update.newer(release(tag), version)
            self.assertEqual(found, new and (new, "there", "abc"), (tag, version))

    def test_a_release_that_cant_be_used_is_a_mistake(self):
        for wrong in (release("newest"), release("v2.0.0", name="other.zip"), release("v2.0.0", digest=None),
                      release("v2.0.0", digest="md5:abc")):
            self.assertRaises(ValueError, update.newer, wrong, "1.0.0")

    def test_the_mods_own_version_is_one(self):
        import main
        self.assertIsNotNone(update.numbers(main.VERSION))


class Question(unittest.TestCase):
    def answer(self, keys, yes="y", no="n", waiting=0):
        """keys: what is typed; the first few are there before the question."""
        typed, said = iter(keys), []
        left = [waiting]

        def kbhit():
            left[0] -= 1
            return left[0] >= 0
        with mock.patch.object(update, "msvcrt", types.SimpleNamespace(kbhit=kbhit, getwch=lambda: next(typed))):
            return update.wanted("Update now?", yes, no, said.append), len(said)

    def test_yes_and_no(self):
        self.assertEqual(self.answer("y"), (True, 1))
        self.assertEqual(self.answer("N"), (False, 1))
        self.assertEqual(self.answer("j", yes="j"), (True, 1))

    def test_another_key_asks_again(self):
        self.assertEqual(self.answer("x\ry"), (True, 3))
        self.assertEqual(self.answer("\xe0Oo", yes="o"), (True, 2))      # End sends an O after its first code

    def test_a_key_from_before_the_question_is_no_answer(self):
        self.assertEqual(self.answer("yn", waiting=1), (False, 1))

    def test_control_c_stops(self):
        self.assertRaises(KeyboardInterrupt, self.answer, "\x03")

    def test_the_letters_are_in_the_question(self):
        for language in FILES.values():
            words = STRINGS.mod[language]
            letters = words["update_yes"], words["update_no"]
            self.assertNotEqual(*letters)
            asked = words["update_question"].split()
            self.assertEqual((asked[-3].lower(), asked[-1].lower()), letters, language)


class Files(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name
        self.root, self.work = os.path.join(self.folder, "mod"), os.path.join(self.folder, "mod", "update")
        write(self.root, Heavenfall_exe="old", data__words_txt="old", data__gone_txt="old", internal__a_dll="old",
              settings_txt="mine", star_wav="mine", mod_log="mine")
        for name, value in (("WORK", self.work), ("LOG", os.path.join(self.root, "update.log"))):
            patched = mock.patch.object(update, name, value)
            patched.start()
            self.addCleanup(patched.stop)

    def test_the_players_files_stay(self):
        new = os.path.join(self.work, "new")
        write(new, Heavenfall_exe="new", data__words_txt="new", data__more_txt="new", internal__a_dll="new")
        update.install(new, self.root, os.path.join(self.work, "old"))
        update.clean()
        self.assertEqual(contents(self.root), {
            "Heavenfall.exe": "new", "data/words.txt": "new", "data/more.txt": "new", "internal/a.dll": "new",
            "settings.txt": "mine", "star.wav": "mine", "mod.log": "mine"})

    def test_all_or_nothing(self):
        before = contents(self.root)
        new = os.path.join(self.work, "new")
        write(new, Heavenfall_exe="new", data__words_txt="new", internal__a_dll="new")
        real, left = os.rename, [5]

        def rename(source, target):
            left[0] -= 1
            if left[0] == 0:
                raise PermissionError("in use")
            real(source, target)
        with mock.patch.object(update.os, "rename", rename):
            self.assertRaises(PermissionError, update.install, new, self.root, os.path.join(self.work, "old"))
        update.clean()
        self.assertEqual(contents(self.root), before)

    def test_download_and_whole_start(self):
        site = os.path.join(self.folder, "site")
        os.makedirs(site)
        with zipfile.ZipFile(os.path.join(site, update.ZIP), "w") as z:
            z.writestr(update.EXE, "new")
            z.writestr("data/words.txt", "new")
        with open(os.path.join(site, update.ZIP), "rb") as f:
            digest = hashlib.sha256(f.read()).hexdigest()

        class Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *args):
                pass
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=site))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        address = "http://127.0.0.1:%d/%s" % (server.server_port, update.ZIP)
        words = STRINGS.mod["en"]
        for wants, sha, exe, started, last in ((False, digest, "old", 0, words["update_question"]),
                                               (True, "0" * 64, "old", 0, words["update_failed"]),
                                               (True, digest, "new", 1, words["update_downloading"])):
            speech, new_one = mock.MagicMock(), mock.Mock()
            with mock.patch.multiple(update, Speech=lambda speech=speech: speech, start_new=new_one,
                                     ask_github=lambda version, sha=sha: ("1.1.0", address, sha),
                                     is_running=lambda mod: False, print=lambda *a, **k: None, create=True,
                                     wanted=lambda question, yes, no, say, wants=wants: (say(question), wants)[1]), \
                    mock.patch.object(update.sys, "frozen", True, create=True), \
                    mock.patch.object(paths, "ROOT", self.root), \
                    mock.patch.object(paths, "SETTINGS", os.path.join(self.root, "settings.txt")):
                update.look("Heavenfall", "1.0.0", words)
            self.assertEqual(contents(self.root)["Heavenfall.exe"], exe)
            self.assertEqual(new_one.call_count, started)
            self.assertEqual(speech.say.call_args.args[0], last.format(mod="Heavenfall", new="1.1.0", old="1.0.0"))
        self.assertEqual(contents(self.root)["settings.txt"], "mine")

    def test_switched_off_asks_nothing(self):
        write(self.root, settings_txt="updates = off\n")
        with mock.patch.multiple(update, ask_github=mock.Mock(), is_running=lambda mod: False), \
                mock.patch.object(update.sys, "frozen", True, create=True), \
                mock.patch.object(paths, "SETTINGS", os.path.join(self.root, "settings.txt")):
            update.look("Heavenfall", "1.0.0", STRINGS.mod["en"])
            update.ask_github.assert_not_called()


if __name__ == "__main__":
    unittest.main()
