"""Pick the iPhone simulator the tests run on. Used by .github/workflows/ios.yml.

Reads what "xcodebuild -showdestinations" printed and prints the id of one iPhone simulator:
the newest iOS, and on it the plain model with the highest number (iPhone 16 before
iPhone 16 Pro Max). Asking xcodebuild, not "simctl list", gives only the simulators this
Xcode can really use.

    xcodebuild -project BookingToolbox.xcodeproj -scheme BookingToolbox -showdestinations | python3 tools/pick_simulator.py

--sdk 18.5   the iOS this Xcode builds for. Simulators on a newer iOS are then left out,
             unless there is no other: an older Xcode is there to try an older iOS, and a
             Mac with several Xcodes also lists the simulators of the newer ones.
--name       print "iPhone 16, iOS 18.5" in place of the id, for the report.
"""
import re
import sys


def simulators(text):
    """Every iPhone simulator in the text: (iOS version as numbers, name, id)."""
    found = []
    for inside in re.findall(r"\{([^{}]*)\}", text):
        fields = {}
        for part in inside.split(","):
            key, colon, value = part.strip().partition(":")
            if colon:
                fields[key.strip()] = value.strip()
        name, version, device = fields.get("name", ""), fields.get("OS", ""), fields.get("id", "")
        if fields.get("platform") != "iOS Simulator" or not name.startswith("iPhone"):
            continue
        if not re.fullmatch(r"[0-9A-Fa-f-]{36}", device) or not re.fullmatch(r"\d+(\.\d+)*", version):
            continue    # "Any iOS Simulator Device" and other placeholders
        found.append((tuple(int(number) for number in version.split(".")), name, device))
    return found


def numbers(version):
    """ "18.5" as (18, 5); () when it is not a version."""
    return tuple(int(number) for number in version.split(".")) if re.fullmatch(r"\d+(\.\d+)*", version or "") else ()


def choose(found, sdk=""):
    """The simulator to use as (iOS version, name, id), or None when there is no iPhone simulator."""
    def order(one):
        version, name, _ = one
        plain = re.fullmatch(r"iPhone (\d+)", name)
        return (version, 1 if plain else 0, int(plain.group(1)) if plain else 0, name)

    limit = numbers(sdk)
    # A simulator on 26.0.1 counts as 26.0: only its first two numbers are compared.
    not_newer = [one for one in found if one[0][:2] <= limit] if limit else []
    return max(not_newer or found, key=order) if found else None


def best(found, sdk=""):
    """The id to use, or "" when there is no iPhone simulator."""
    chosen = choose(found, sdk)
    return chosen[2] if chosen else ""


def describe(one):
    """ "iPhone 16, iOS 18.5" """
    version, name, _ = one
    return "%s, iOS %s" % (name, ".".join(str(number) for number in version))


def main(arguments=None):
    arguments = list(sys.argv[1:] if arguments is None else arguments)
    sdk = ""
    if "--sdk" in arguments:
        place = arguments.index("--sdk")
        sdk = arguments[place + 1] if place + 1 < len(arguments) else ""
    chosen = choose(simulators(sys.stdin.read()), sdk)
    if not chosen:
        sys.stderr.write("No iPhone simulator among the destinations.\n")
        return 1
    print(describe(chosen) if "--name" in arguments else chosen[2])
    return 0


if __name__ == "__main__":
    sys.exit(main())
