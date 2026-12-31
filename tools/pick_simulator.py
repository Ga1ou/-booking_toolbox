"""Pick the iPhone simulator the tests run on. Used by .github/workflows/ios.yml.

Reads what "xcodebuild -showdestinations" printed and prints the id of one iPhone simulator:
the newest iOS, and on it the plain model with the highest number (iPhone 16 before
iPhone 16 Pro Max). Asking xcodebuild, not "simctl list", gives only the simulators this
Xcode can really use.

    xcodebuild -project BookingToolbox.xcodeproj -scheme BookingToolbox -showdestinations | python3 tools/pick_simulator.py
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


def best(found):
    """The id to use, or "" when there is no iPhone simulator."""
    def order(one):
        version, name, _ = one
        plain = re.fullmatch(r"iPhone (\d+)", name)
        return (version, 1 if plain else 0, int(plain.group(1)) if plain else 0, name)

    return max(found, key=order)[2] if found else ""


def main():
    chosen = best(simulators(sys.stdin.read()))
    if not chosen:
        sys.stderr.write("No iPhone simulator among the destinations.\n")
        return 1
    print(chosen)
    return 0


if __name__ == "__main__":
    sys.exit(main())
