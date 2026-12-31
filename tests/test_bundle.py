"""Checks that need no Mac: the tool list, the copied pages, the Xcode project file, the icon.

The app itself is built and used on an iPhone simulator by .github/workflows/ios.yml.
These tests catch the mistakes that would only show up there much later:
a page changed by hand, a file missing from the app, a Swift file the project does not know.

    python -m unittest discover -s tests -v
"""
import hashlib
import io
import json
import os
import re
import struct
import sys
import unittest
import xml.dom.minidom

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
APP = os.path.join(ROOT, "BookingToolbox")
WEB = os.path.join(APP, "Web")
PROJECT = os.path.join(ROOT, "BookingToolbox.xcodeproj", "project.pbxproj")
SCHEME = os.path.join(ROOT, "BookingToolbox.xcodeproj", "xcshareddata", "xcschemes", "BookingToolbox.xcscheme")
ICON = os.path.join(APP, "Assets.xcassets", "AppIcon.appiconset", "icon-1024.png")
SOURCE_FOLDERS = ["BookingToolbox", "BookingToolboxTests", "BookingToolboxUITests"]

sys.path.insert(0, os.path.join(ROOT, "tools"))
import pick_simulator  # noqa: E402  (tools/ is not a package)


def read(path):
    with open(path, encoding="utf-8") as file:
        return file.read()


def read_bytes(path):
    with open(path, "rb") as file:
        return file.read()


def tools():
    return json.loads(read(os.path.join(APP, "Tools.json")))


def sources():
    return json.loads(read(os.path.join(WEB, "SOURCES.json")))


class ToolListTest(unittest.TestCase):
    """BookingToolbox/Tools.json: what the home screen lists."""

    def test_there_are_the_three_tools_in_order(self):
        self.assertEqual([tool["folder"] for tool in tools()], ["restaurant", "train", "hsr"])

    def test_every_tool_says_what_the_app_needs(self):
        for tool in tools():
            self.assertEqual(sorted(tool), ["folder", "repository", "subtitle", "title"], tool)
            for key, value in tool.items():
                self.assertIsInstance(value, str, key)
                self.assertTrue(value.strip(), key)
            self.assertRegex(tool["folder"], r"^[a-z]+$")
            self.assertRegex(tool["repository"], r"^[a-z_]+$")

    def test_no_two_tools_share_a_folder_or_a_name(self):
        for key in ("folder", "title", "repository"):
            values = [tool[key] for tool in tools()]
            self.assertEqual(len(values), len(set(values)), key)


class CopiedPagesTest(unittest.TestCase):
    """BookingToolbox/Web/: the pages as tools/sync_web.py copied them."""

    def test_every_tool_has_its_page(self):
        for tool in tools():
            folder = os.path.join(WEB, tool["folder"])
            for name in ("index.html", "app.css", "app.js", "booking.js", "icon-180.png"):
                self.assertTrue(os.path.isfile(os.path.join(folder, name)), "%s/%s" % (tool["folder"], name))

    def test_the_record_names_the_same_tools_and_repositories(self):
        record = sources()
        self.assertEqual(sorted(record), sorted(tool["folder"] for tool in tools()))
        for tool in tools():
            entry = record[tool["folder"]]
            self.assertEqual(entry["repository"], "https://github.com/Ga1ou/" + tool["repository"])
            self.assertRegex(entry["commit"], r"^[0-9a-f]{40}$")

    def test_no_copied_file_was_changed_by_hand(self):
        for folder, entry in sources().items():
            for name, checksum in entry["files"].items():
                content = read_bytes(os.path.join(WEB, folder, name))
                self.assertEqual(hashlib.sha256(content).hexdigest(), checksum,
                                 "%s/%s differs from the commit it was copied from. "
                                 "Change the page in its own repository, then run tools/sync_web.py" % (folder, name))

    def test_nothing_else_is_in_the_folder(self):
        record = sources()
        self.assertEqual(sorted(os.listdir(WEB)), sorted(list(record) + ["SOURCES.json"]))
        for folder, entry in record.items():
            self.assertEqual(sorted(os.listdir(os.path.join(WEB, folder))), sorted(entry["files"]), folder)

    def test_no_copied_text_file_has_windows_line_endings(self):
        # Git must not rewrite these files on a Windows computer, or the checksums stop matching.
        self.assertIn("BookingToolbox/Web/** -text", read(os.path.join(ROOT, ".gitattributes")))


class PagesStayInsideTheAppTest(unittest.TestCase):
    """A page loads its own files only, so it opens with no network."""

    def pages(self):
        return [(tool["folder"], read(os.path.join(WEB, tool["folder"], "index.html"))) for tool in tools()]

    def test_every_page_forbids_everything_but_its_own_files(self):
        for folder, page in self.pages():
            policy = re.search(r'http-equiv="Content-Security-Policy"\s+content="([^"]*)"', page)
            self.assertIsNotNone(policy, folder)
            rules = [rule.strip() for rule in policy.group(1).split(";")]
            self.assertIn("default-src 'none'", rules, folder)
            self.assertIn("script-src 'self'", rules, folder)

    def test_every_file_a_page_asks_for_is_in_its_folder(self):
        for folder, page in self.pages():
            asked = re.findall(r'<(?:script|link|img)\b[^>]*?\b(?:src|href)="([^"]+)"', page)
            self.assertTrue(asked, folder)
            for name in asked:
                self.assertNotRegex(name, r"^(?:[a-z]+:|/|\.\.)", "%s asks for %s" % (folder, name))
                self.assertTrue(os.path.isfile(os.path.join(WEB, folder, name)), "%s/%s" % (folder, name))

    def test_no_page_has_a_script_written_into_it(self):
        for folder, page in self.pages():
            for attributes, body in re.findall(r"<script\b([^>]*)>(.*?)</script>", page, re.S):
                self.assertIn("src=", attributes, folder)
                self.assertEqual(body.strip(), "", folder)


class ProjectFileTest(unittest.TestCase):
    """BookingToolbox.xcodeproj: written without Xcode, so check it knows every file."""

    def setUp(self):
        self.project = read(PROJECT)

    def swift_files(self):
        found = []
        for folder in SOURCE_FOLDERS:
            for name in sorted(os.listdir(os.path.join(ROOT, folder))):
                if name.endswith(".swift"):
                    found.append((folder, name))
        return found

    def test_every_swift_file_is_in_the_project_and_gets_compiled(self):
        self.assertGreaterEqual(len(self.swift_files()), 8)
        for folder, name in self.swift_files():
            self.assertEqual(self.project.count("path = %s;" % name), 1, "%s/%s is not a file of the project" % (folder, name))
            self.assertEqual(self.project.count("/* %s in Sources */ = {isa = PBXBuildFile;" % name), 1,
                             "%s/%s is not compiled" % (folder, name))

    def test_every_file_the_project_names_exists(self):
        on_disk = {name for _, name in self.swift_files()}
        named = set(re.findall(r"path = (\w+\.swift);", self.project))
        self.assertEqual(named, on_disk)

    def test_the_pages_the_list_and_the_pictures_go_into_the_app(self):
        for name, kind in (("Web", "folder"), ("Tools.json", "text.json"), ("Assets.xcassets", "folder.assetcatalog")):
            self.assertIn("lastKnownFileType = %s; path = %s;" % (kind, name), self.project)
            self.assertIn("/* %s in Resources */ = {isa = PBXBuildFile;" % name, self.project)
            self.assertTrue(os.path.exists(os.path.join(APP, name)), name)

    def test_every_object_is_defined_once_and_every_id_points_at_one(self):
        defined = re.findall(r"^\t\t([0-9A-F]{24})(?: /\*.*?\*/)? = \{", self.project, re.M)
        self.assertEqual(len(defined), len(set(defined)))
        used = set(re.findall(r"\b[0-9A-F]{24}\b", self.project))
        self.assertEqual(used - set(defined), set())

    def test_the_brackets_match(self):
        self.assertEqual(self.project.count("{"), self.project.count("}"))
        self.assertEqual(self.project.count("("), self.project.count(")"))

    def test_no_team_is_written_into_the_project(self):
        # The Team is chosen in Xcode by whoever installs the app. It stays out of the repository.
        teams = set(re.findall(r"DEVELOPMENT_TEAM = ([^;]*);", self.project))
        self.assertEqual(teams, {'""'})
        self.assertNotIn("PROVISIONING_PROFILE", self.project)

    def test_the_name_under_the_icon_and_the_oldest_ios(self):
        self.assertEqual(self.project.count('INFOPLIST_KEY_CFBundleDisplayName = "訂票訂位";'), 2)
        self.assertEqual(set(re.findall(r"IPHONEOS_DEPLOYMENT_TARGET = ([^;]*);", self.project)), {"16.0"})

    def test_the_scheme_runs_the_app_and_both_sets_of_tests(self):
        scheme = xml.dom.minidom.parse(SCHEME)
        tested = [reference.getAttribute("BlueprintName")
                  for testable in scheme.getElementsByTagName("TestableReference")
                  for reference in testable.getElementsByTagName("BuildableReference")]
        self.assertEqual(tested, ["BookingToolboxTests", "BookingToolboxUITests"])
        for reference in scheme.getElementsByTagName("BuildableReference"):
            target = reference.getAttribute("BlueprintIdentifier")
            name = reference.getAttribute("BlueprintName")
            self.assertIn("%s /* %s */ = {\n\t\t\tisa = PBXNativeTarget;" % (target, name), self.project)


class AppIconTest(unittest.TestCase):
    """iOS wants one square picture of 1024 x 1024 with no see-through parts."""

    def test_the_icon_is_1024_square_without_transparency(self):
        data = read_bytes(ICON)
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        width, height, depth, colour_type = struct.unpack(">IIBB", data[16:26])
        self.assertEqual((width, height), (1024, 1024))
        self.assertEqual(depth, 8)
        self.assertEqual(colour_type, 2, "2 means red, green, blue with no alpha channel")

    def test_the_catalogue_names_the_icon_file(self):
        catalogue = json.loads(read(os.path.join(os.path.dirname(ICON), "Contents.json")))
        self.assertEqual([image["filename"] for image in catalogue["images"]], ["icon-1024.png"])


class PickSimulatorTest(unittest.TestCase):
    """tools/pick_simulator.py: which simulator the build machine uses."""

    LISTING = """
        Available destinations for the "BookingToolbox" scheme:
            { platform:iOS, id:dvtdevice-DVTiPhonePlaceholder-iphoneos:placeholder, name:Any iOS Device }
            { platform:iOS Simulator, id:dvtdevice-DVTiOSDeviceSimulatorPlaceholder-iphonesimulator:placeholder, name:Any iOS Simulator Device }
            { platform:iOS Simulator, arch:arm64, id:11111111-2222-3333-4444-555555555555, OS:18.2, name:iPhone 16 Pro Max }
            { platform:iOS Simulator, arch:arm64, id:AAAAAAAA-2222-3333-4444-555555555555, OS:18.2, name:iPhone 16 }
            { platform:iOS Simulator, arch:arm64, id:BBBBBBBB-2222-3333-4444-555555555555, OS:17.5, name:iPhone 17 }
            { platform:iOS Simulator, id:CCCCCCCC-2222-3333-4444-555555555555, OS:18.10, name:iPad Air 11-inch (M2) }
    """

    def test_it_takes_the_plain_iphone_on_the_newest_ios(self):
        found = pick_simulator.simulators(self.LISTING)
        self.assertEqual(len(found), 3)
        self.assertEqual(pick_simulator.best(found), "AAAAAAAA-2222-3333-4444-555555555555")

    def test_a_newer_ios_wins_over_a_newer_model(self):
        listing = self.LISTING + "{ platform:iOS Simulator, id:DDDDDDDD-2222-3333-4444-555555555555, OS:18.10, name:iPhone SE (3rd generation) }"
        self.assertEqual(pick_simulator.best(pick_simulator.simulators(listing)), "DDDDDDDD-2222-3333-4444-555555555555")

    def test_no_iphone_gives_nothing(self):
        self.assertEqual(pick_simulator.best(pick_simulator.simulators("{ platform:macOS, id:1, name:My Mac }")), "")

    # What Xcode 16.4 listed on GitHub's macos-15 Mac, which also has Xcode 26 and its simulators.
    SEVERAL_XCODES = """
            { platform:iOS Simulator, arch:arm64, id:11111111-0000-0000-0000-000000000185, OS:18.5, name:iPhone 16 }
            { platform:iOS Simulator, arch:arm64, id:22222222-0000-0000-0000-000000000185, OS:18.5, name:iPhone 16 Pro }
            { platform:iOS Simulator, arch:arm64, id:33333333-0000-0000-0000-000000000186, OS:18.6, name:iPhone 16 }
            { platform:iOS Simulator, arch:arm64, id:44444444-0000-0000-0000-000000002601, OS:26.0.1, name:iPhone 17 }
            { platform:iOS Simulator, arch:arm64, id:55555555-0000-0000-0000-000000000262, OS:26.2, name:iPhone 17 }
    """

    def test_an_older_xcode_stays_on_the_ios_it_builds_for(self):
        found = pick_simulator.simulators(self.SEVERAL_XCODES)
        self.assertEqual(pick_simulator.best(found), "55555555-0000-0000-0000-000000000262")
        self.assertEqual(pick_simulator.best(found, "18.5"), "11111111-0000-0000-0000-000000000185")
        self.assertEqual(pick_simulator.best(found, "18.6"), "33333333-0000-0000-0000-000000000186")
        # 26.0.1 is still iOS 26.0.
        self.assertEqual(pick_simulator.best(found, "26.0"), "44444444-0000-0000-0000-000000002601")

    def test_only_newer_simulators_are_better_than_none(self):
        found = pick_simulator.simulators(self.SEVERAL_XCODES)
        self.assertEqual(pick_simulator.best(found, "17.0"), "55555555-0000-0000-0000-000000000262")
        self.assertEqual(pick_simulator.best(found, "not a version"), "55555555-0000-0000-0000-000000000262")

    def test_the_command_prints_the_id_or_the_name(self):
        def run(arguments, listing):
            read, written = sys.stdin, sys.stdout
            sys.stdin, sys.stdout = io.StringIO(listing), io.StringIO()
            try:
                code = pick_simulator.main(arguments)
                return code, sys.stdout.getvalue().strip()
            finally:
                sys.stdin, sys.stdout = read, written

        self.assertEqual(run(["--sdk", "18.5"], self.SEVERAL_XCODES), (0, "11111111-0000-0000-0000-000000000185"))
        self.assertEqual(run(["--sdk", "18.5", "--name"], self.SEVERAL_XCODES), (0, "iPhone 16, iOS 18.5"))
        self.assertEqual(run(["--name"], self.SEVERAL_XCODES), (0, "iPhone 17, iOS 26.2"))
        self.assertEqual(run([], self.LISTING), (0, "AAAAAAAA-2222-3333-4444-555555555555"))


class NothingPersonalTest(unittest.TestCase):
    """This repository's own files hold no ID number, mobile number or private e-mail address.

    The copied pages are checked in their own repositories; the restaurants' public
    telephone numbers in them are not personal data.
    """

    TEXT = (".swift", ".py", ".json", ".md", ".yml", ".pbxproj", ".xcscheme", ".svg", ".gitignore", ".gitattributes")

    def own_files(self):
        for folder, folders, names in os.walk(ROOT):
            folders[:] = [name for name in folders if name not in (".git", "Web", "__pycache__", "build")]
            for name in names:
                if name.endswith(self.TEXT) or name in ("LICENSE",):
                    yield os.path.join(folder, name)

    def test_no_id_number_mobile_number_or_private_address(self):
        checked = 0
        for path in self.own_files():
            if os.path.abspath(path) == os.path.abspath(__file__):
                continue
            text = read(path)
            name = os.path.relpath(path, ROOT)
            self.assertNotRegex(text, r"(?<![A-Za-z0-9])[A-Z][12]\d{8}(?!\d)", name)
            self.assertNotRegex(text, r"(?<!\d)09\d{2}[- ]?\d{3}[- ]?\d{3}(?!\d)", name)
            for address in re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", text):
                self.assertTrue(address.endswith("users.noreply.github.com"), "%s has %s" % (name, address))
            checked += 1
        self.assertGreater(checked, 15)


if __name__ == "__main__":
    unittest.main()
